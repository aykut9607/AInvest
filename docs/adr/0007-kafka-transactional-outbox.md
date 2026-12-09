# ADR-0007: Kafka events with a transactional outbox and event-id idempotency

**Status:** Accepted (the event schemas in `contracts/events/` are a v1 draft pending the second developer's approval)
**Date:** 2026-12-08

## Context
ADR-0006 chose Kafka. Phase 4 has to use it without breaking what already works: Finance calls IQ over REST
(`calculate-iq`, Polly), and IQ, AI and Notification must also learn about every profile change and every new score.
Two problems come with that:

- **Dual writes.** Publishing to Kafka straight from the request handler has two failure modes. The database commit
  succeeds but the publish fails (Kafka down, process crash): the change is lost for the consumers. Or the publish
  succeeds and the commit fails: consumers act on a change that never happened. A database transaction cannot
  include Kafka.
- **Duplicates.** Any publisher that retries delivers at least once, so a consumer will see the same event twice.
  Before Phase 4 a retried `calculate` could already leave a second `iq_history` row.

The REST path, the CI jobs and the compose smoke test (ADR-0011) must keep working on machines where no broker runs.

## Decision
- **Contract:** `contracts/events/` (JSON Schema 2020-12, checked in CI). One envelope (`event_id` UUID, `event_type`,
  `occurred_at`, `user_id`, `correlation_id`, `payload`). **Topic = `event_type`, message key = `user_id`**, so one
  user's events stay in one partition, in order. Topics are created by `kafka-init` in `docker-compose.yml`
  (3 partitions, plus a `<topic>.dlq` twin each); automatic topic creation is off, so a typo fails instead of creating
  a topic. Breaking changes mean a new `v2` topic.
- **Transactional outbox in each producing service.** The event row is written in the same database transaction as
  the change; a background worker publishes it later and marks it published after the broker's ack.
  - Finance: `outbox_messages` (Postgres, migration `AddOutboxMessages`) is added in the same `SaveChanges` as the
    profile (`EfFinancialProfileDal.UpsertAsync`). `OutboxPublisher` sends the oldest rows first with an idempotent
    producer (`acks=all`). A failed row gets exponential backoff (1 s … 5 min) and **later rows of the same user wait
    behind it**, other users go on. After `MaxAttempts` (10) the row is dead-lettered and copied to
    `finance.profile.updated.v1.dlq`. A broker outage is not the row's fault: the round stops and no attempt is used up.
  - IQ: `outbox_messages` (SQL Server, migration `AddEventProcessing`) is written in one transaction with the result,
    the `iq_history` row and the saga state (`EfIqEventDal.SaveWithEventsAsync`). On a publish error the round stops
    so that a user's later events are not sent first; there is no dead-lettering on this side yet.
- **Idempotency by `event_id`.** IQ records each consumed event in `processed_events` (`event_id` PK) **in the same
  transaction as its effect**, with `UPDLOCK, HOLDLOCK` so two concurrent deliveries cannot both insert. A duplicate
  writes nothing. The consumer (`KafkaConsumerService`) has auto commit off and **commits the offset only after that
  transaction committed**; a technical error seeks back to the same offset and retries, a poison message (not an
  envelope, wrong type, unscorable profile) is logged and skipped. The AI side is described in ADR-0008.
- **REST + event must not calculate twice.** With Kafka on, a saved profile reaches IQ twice: through the event and
  through the client's `calculate-iq` call. Decision: they share one idempotency key. Finance passes the `event_id` of
  the profile's `finance.profile.updated.v1` outbox row to IQ's `POST /calculate` as `X-Source-Event-Id`, and IQ
  records it in `processed_events` exactly like a consumed event. Whichever path comes second finds the key and
  returns the existing result instead of a second history row and a second saga (tests: `SourceEventIdTests` in
  both services). A PUT that changes nothing publishes no event at all.
- **Off by default.** `Kafka:Enabled` (.NET) and `KAFKA_ENABLED` (AI) are `false`: no outbox row, no producer, no
  consumer, no worker, and the services behave exactly as before Phase 4. CI and the compose smoke test do not set
  them, so they run unchanged and need no broker.

## Consequences
- A committed change always has its event, and an event never announces a change that was rolled back, also when
  Kafka is down for hours (the rows wait). Verified by Testcontainers tests: one `PUT` gives exactly one message, a
  failing outbox insert rolls the profile back, the same profile event delivered twice gives one `iq_history` row and
  one `financial-iq.calculated.v1`.
- Delivery is at least once, so every consumer must be idempotent; that is the price of not using Kafka
  transactions.
- Both workers assume one running instance; scaling out needs a row lease (`FOR UPDATE SKIP LOCKED` / `READPAST`).
- Outbox rows are kept after publishing (audit, replay); they will need a cleanup job.
- Open items for the second approval are listed in `contracts/events/README.md` (profile delete, market events
  without a user, unchanged saves, `occurred_at` precision).
