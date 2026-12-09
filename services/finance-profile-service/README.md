# Finance Profile Service

.NET 10, EF Core, Postgres `finance_db`, port 5293. Profile CRUD (`PUT /api/Profiles/{userId}` replaces the whole
profile), `calculate-iq` (REST + Polly to Financial IQ), `debt-payoff`. Overview of all services: the repo `README.md`.

## Transactional outbox: `finance.profile.updated.v1` (Faz 4)

**Off by default.** Without `Kafka:Enabled=true` nothing below runs: no outbox row, no producer, no worker; the REST
behaviour (including the Polly call to IQ) is unchanged either way.

### Problem
IQ and Notification must learn about every profile change. Publishing to Kafka straight from the request has two
failure modes: the database commit succeeds but the publish fails (Kafka down, process crash) → the change is lost
for the consumers; or the publish succeeds and the commit fails → consumers act on a change that never happened.
A database transaction cannot include Kafka.

### Solution
- The event is written to `outbox_messages` **in the same `SaveChanges` (= one Postgres transaction)** as the profile
  (`EfFinancialProfileDal.UpsertAsync`). Committed profile ⇔ committed event. Payload = the stored profile exactly as
  `GET /api/Profiles/{userId}` returns it; `correlation_id` = the request's `X-Correlation-ID` (or a new UUID).
  A PUT that changes nothing (same values; id and timestamps ignored, 30000 = 30000.00) writes no event.
- **No double calculation:** the web saves the profile (→ event → IQ calculates) and then calls `calculate-iq`
  (REST → IQ). Finance sends the user's latest profile `event_id` on that REST call as `X-Source-Event-Id`; IQ treats
  it as the same idempotency key as the event, so whichever path comes first calculates and the other gets the
  saved result back. Kafka off or no event yet: no header, as before.
- `OutboxPublisherService` (BackgroundService) runs `OutboxPublisher` every `PollIntervalMs`: oldest unpublished rows
  first, envelope of `contracts/events/envelope.v1.schema.json`, topic `finance.profile.updated.v1`, key = `user_id`,
  Confluent.Kafka **idempotent producer, `acks=all`**; `published_at` is set after the broker's ack.
- Failures: the row gets `attempts + 1`, `last_error`, `next_attempt_at` (1 s, 2 s, 4 s … max 5 min); later rows of
  the **same user** wait behind it (per-user order), other users go on. After `MaxAttempts` (10) the row is
  `dead_lettered_at` and copied to `finance.profile.updated.v1.dlq`. Kafka unreachable (timeout, no broker, missing
  topic) is not the message's fault: the round stops, attempts are not used up, the worker backs off.
- Delivery is **at least once** (crash between ack and UPDATE → that row is sent again); consumers skip a known
  `event_id` (`processed_events`). One running instance is assumed (no row lease yet).
- Table: `outbox_messages` (migration `AddOutboxMessages`): `id` bigint identity, `event_id` uuid unique,
  `event_type`, `aggregate_key` (= user_id), `correlation_id`, `payload` jsonb, `occurred_at`, `published_at`,
  `attempts`, `next_attempt_at`, `last_error`, `dead_lettered_at`; partial index `ix_outbox_messages_pending`
  (`WHERE published_at IS NULL AND dead_lettered_at IS NULL`) so the worker's query reads only the backlog;
  `ix_outbox_messages_user_event` (`aggregate_key, event_type, id`, migration `AddOutboxUserEventIndex`) for the
  latest-event lookup of `calculate-iq`.

Settings (`appsettings.json` → `Kafka`, env `Kafka__Enabled=true`): `Enabled`, `BootstrapServers` (localhost:9092),
`Outbox:PollIntervalMs` 1000, `BatchSize` 100, `MaxAttempts` 10, `BaseRetryDelayMs` 1000, `MaxRetryDelayMs` 300000,
`MessageTimeoutMs` 15000, `DeadLetterSuffix` `.dlq`.

### Measurement
- Unit tests (`FinanceProfile.Tests/Outbox`, 46): profile + outbox row in **one** `SaveChanges`; payload deep-equals
  the GET response; disabled flag and rejected requests write no row; order, backoff, per-user blocking,
  dead-lettering, broker outage without using up attempts; unchanged PUT → no event, any field change → event;
  `X-Source-Event-Id` = the latest event's id (Kafka on), absent when off or when the user has no event.
- Integration tests (`Category=Integration`, real Postgres + Kafka via Testcontainers, 8 Dec 2026, ~32 s with
  container start): a `PUT` produces **exactly one** message (no second copy within 3 s) with the six envelope fields,
  the request's correlation id and the full profile, and the row is marked published; a failing outbox insert
  (invalid jsonb) **rolls the profile back** too.

### Try it locally
```powershell
docker compose up -d postgres kafka kafka-init        # kafka-init creates the topics, then exits
docker logs ainvest-kafka-init                        # list of topics
cd services\finance-profile-service\src\FinanceProfile.Api
dotnet ef database update                             # adds outbox_messages
$env:Kafka__Enabled = "true"; dotnet run --launch-profile http
```
Second terminal: watch the topic, then save a profile (directly on 5293 in development, or through the gateway):
```powershell
docker exec -it ainvest-kafka /opt/kafka/bin/kafka-console-consumer.sh --bootstrap-server localhost:9092 `
  --topic finance.profile.updated.v1 --from-beginning --property print.key=true --property print.headers=true
```
```powershell
Invoke-RestMethod -Method Put http://localhost:5293/api/Profiles/demo-outbox -ContentType application/json `
  -Headers @{ "X-Correlation-ID" = "demo-corr-1" } `
  -Body '{"monthlyIncome":30000,"monthlyExpenses":25000,"monthlyDebtPayment":7000,"totalDebt":90000,"cashReserve":3000,"investmentAmount":10000,"impatienceLevel":3}'
docker exec ainvest-postgres psql -U ainvest -d finance_db -c "SELECT id, event_type, aggregate_key, correlation_id, published_at, attempts, last_error, dead_lettered_at FROM outbox_messages ORDER BY id DESC LIMIT 5;"
```
Tests: `dotnet test services\finance-profile-service\src\FinanceProfile.Tests` (integration tests skipped);
with Docker running: `$env:AINVEST_INTEGRATION_TESTS = "1"; dotnet test services\finance-profile-service\src\FinanceProfile.Tests --filter "Category=Integration"`.
Stop afterwards: `docker compose stop kafka` (Kafka ~0.5 GB; keep it off while Ollama runs).

## OpenTelemetry (Faz 6)
`Observability/Telemetry.cs`, wired like the gateway's: spans for incoming requests (health checks filtered out),
the HTTP calls to IQ (traceparent goes on), Postgres commands (Npgsql) and every outbox send (`send <topic>`,
producer span with `correlation.id`, `messaging.*` tags; the idle outbox poll is not traced; the Kafka message gets a
`traceparent` header). Metrics: ASP.NET Core, HttpClient and the outbox counters `outbox.published`, `outbox.failed`,
`outbox.dead_lettered` (meter `FinanceProfile.Outbox`). Exported only when `OTEL_EXPORTER_OTLP_ENDPOINT` is set
(`docker-compose.observability-apps.yml` does); service name `finance-profile-service` (or `OTEL_SERVICE_NAME`).

## OpenAPI
`contracts/openapi/finance-profile-service.yaml` is generated from the code (Swashbuckle, the document of
`/swagger/v1/swagger.json`) by `FinanceProfile.Tests/OpenApi/OpenApiContractTests.cs`, which fails when the file and
the code differ. After an intended API change:
`$env:OPENAPI_WRITE = "1"; dotnet test services\finance-profile-service\src\FinanceProfile.Tests --filter "FullyQualifiedName~OpenApiContract"; Remove-Item Env:OPENAPI_WRITE`
