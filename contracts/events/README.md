# Kafka events v1

> **v1 DRAFT, pending Aykut's approval.** `contracts/` changes need both developers. Until approved, names and
> fields may still change; after approval a breaking change means a new `v2` topic, never an edit of `v1`.

Every file here is a JSON Schema (2020-12) with one example; CI checks them with `.github/scripts/check_contracts.py`
(the schema is valid and its example passes). Each event schema is self-contained (the envelope is repeated, not
`$ref`-ed) so a consumer can validate with one file.

## Envelope (`envelope.v1.schema.json`)

```json
{ "event_id": "uuid v4", "event_type": "finance.profile.updated.v1", "occurred_at": "2026-12-08T10:00:00.123Z",
  "user_id": "<token sub>", "correlation_id": "<X-Correlation-ID or new uuid>", "payload": { "...": "camelCase" } }
```

- Envelope fields are snake_case, `payload` is camelCase (same names as the REST APIs). JSON, UTF-8, times in UTC with `Z`.
- **Topic name = `event_type`. Message key = `user_id`**, so one user's events keep their order (one partition per key).
- Kafka headers `event_id`, `event_type`, `correlation_id` repeat the body for tooling; the body is the source.
  With OpenTelemetry on, a `traceparent` header (W3C) carries the producer span so a consumer can continue the trace.
- Unknown payload fields are ignored by consumers (new optional fields may be added in v1). The envelope itself is
  closed (`additionalProperties: false`): a new envelope field is a new envelope version.

## Topics

| Topic (= event type) | Producer → consumers | Schema |
|---|---|---|
| `finance.profile.updated.v1` | Finance Profile (outbox) → Financial IQ, Notification | `finance.profile.updated.v1.schema.json` |
| `financial-iq.calculated.v1` | Financial IQ (outbox) → AI | `financial-iq.calculated.v1.schema.json` |
| `ai.insight.generated.v1` | AI → Financial IQ | `ai.insight.generated.v1.schema.json` |
| `ai.insight.failed.v1` | AI → Financial IQ | `ai.insight.failed.v1.schema.json` |
| `financial-iq.invalidated.v1` | Financial IQ → anyone | `financial-iq.invalidated.v1.schema.json` |
| `market.snapshot.received.v1` | Market Data (later) → AI | `market.snapshot.received.v1.schema.json` (schema only) |

Every topic has a dead-letter twin `<topic>.dlq` (same envelope, extra header `error`): a producer that gives up on a
message after its retries, or a consumer that cannot process one (invalid event), puts it there instead of blocking
the partition. Locally the topics are created by the `kafka-init` service of `docker-compose.yml` (3 partitions,
replication 1; automatic topic creation is off, so a typo in a topic name fails instead of creating a new topic).

## Delivery and idempotency

- Producers write the event in the **same database transaction** as the change (transactional outbox) and a worker
  publishes it later (idempotent producer, `acks=all`). Delivery is **at least once**: the same `event_id` can arrive twice.
- `event_id` is the idempotency key. A consumer records it in its own `processed_events` table
  (`event_id` PK, `event_type`, `processed_at`) **in the same transaction as its effect**; a duplicate is acknowledged
  and skipped. The offset is committed after that transaction.
- `correlation_id` travels on: a consumer copies it into the events it publishes, so one trace covers the whole chain.

## Saga (Financial IQ owns the state: `ai_status` on the result)

```
Finance PUT profile ──outbox──► finance.profile.updated.v1
                                        │
                                        ▼
            Financial IQ calculates (also on REST calculate-iq), ai_status = PENDING_AI
                                        │ outbox
                                        ▼
                           financial-iq.calculated.v1 ──► AI explains
                                                             │
                        ┌────────────────────────────────────┴───────────────────────┐
                        ▼                                                            ▼
             ai.insight.generated.v1                                       ai.insight.failed.v1
                        │                                                            │
     same resultVersion? ── no ──► ignore (result changed meanwhile)                 ▼
                        │ yes                                    ai_status = INVALIDATED (compensation)
                        ▼                                                            │
        ai_status = COMPLETE, explanation stored                                     ▼
                                                                    financial-iq.invalidated.v1 ──► anyone
```

REST behaviour and the `/latest` response stay as they are; `aiStatus` / `aiExplanation` are optional additions.

## Open questions (for Aykut)

1. **Profile delete:** Finance publishes nothing when a profile is deleted. Do IQ / Notification need a
   `finance.profile.deleted.v1` (payload `{ id, userId }`)? Until then a deleted profile simply stops producing events.
2. **Market events without a user:** the envelope requires `user_id`; the draft uses the fixed value `"market"` (one
   partition, ordered). Alternative: allow `user_id: null` for system events and key by pair (`USDTRY`).
3. ~~Unchanged profile~~ decided (8 Dec): a PUT that changes nothing publishes nothing. The REST
   `calculate-iq` sends the user's latest profile `event_id` to IQ as `X-Source-Event-Id`; IQ uses it as the same
   idempotency key as the event, so the event and the REST call calculate one profile state once.
4. **`occurred_at` precision:** producers send up to 7 fractional digits (.NET); Python consumers should parse with
   `datetime.fromisoformat` (3.11+ accepts it).
