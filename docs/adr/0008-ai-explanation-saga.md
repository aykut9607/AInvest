# ADR-0008: A saga for the AI explanation, with INVALIDATED as compensation

**Status:** Accepted (the event schemas in `contracts/events/` are a v1 draft pending the second developer's approval)
**Date:** 2026-12-08

## Context
Every new IQ result should get an AI explanation. The explanation runs a local LLM (seconds, sometimes a minute) in
another service, so it cannot be part of IQ's database transaction, and IQ must not wait for it. Meanwhile the user
can save the profile again, so an explanation can arrive for a result that has already been replaced. Somebody has to
own the state "is this result explained, still pending, or did it fail", and a failure has to be visible instead of
leaving the result pending forever.

## Decision
- **Choreographed saga, state owned by Financial IQ** (`AiSaga.cs`, `IqSagaManager.cs`):
  1. IQ calculates (REST or `finance.profile.updated.v1`), sets `PENDING_AI` and writes
     `financial-iq.calculated.v1` to its outbox, all in one transaction (ADR-0007). The event carries score, segment,
     `factorBreakdown` and `resultVersion`.
  2. The AI explains and answers with `ai.insight.generated.v1` or `ai.insight.failed.v1`, both carrying the same
     `resultVersion`.
  3. `generated` for the current `resultVersion` → `COMPLETE`, explanation stored.
     `failed` for the current `resultVersion` → `INVALIDATED` and, in the same transaction,
     `financial-iq.invalidated.v1` (the compensation step; payload `resultVersion`, `reason`, `causeEventId`).
- **`AiSaga.Decide` is a pure state machine** (no database): an answer whose `resultVersion` is not the current
  result's is **ignored as stale** (a newer saga runs); an answer when the state is not `PENDING_AI` is ignored too.
  `EfIqEventDal.ApplyAiInsightAsync` reads the current `row_version` and the state with `UPDLOCK, HOLDLOCK`, so a
  calculation running at the same moment either finishes first (the answer becomes stale) or waits. The answer's
  `event_id` goes into `processed_events` in every case, also when ignored.
- **The state lives in its own table, `financial_iq_ai_status`** (one row per user: `result_version`, `ai_status`,
  `ai_explanation`, `iq_event_id`), not as two more columns on `financial_iq_results`. `row_version` (the API's
  `resultVersion`) changes on every update of a row; storing the AI's answer on the result row would give the result
  a new version although the score did not change, and everything that compares `resultVersion` (Portfolio's "stale"
  check, the AI's own insight) would see a different result. `/latest` joins the state only when its
  `result_version` matches, as the optional fields `aiStatus` / `aiExplanation`.
- **The AI side** (`services/ai-rag-service/messaging/`, aiokafka, started only with `KAFKA_ENABLED=true`):
  - The same coach as `POST /ai/explain-financial-iq`, fed from the event (no user token needed).
  - **A template answer counts as generated.** When the model is down, or its text fails the output checks
    (ADR-0012), the deterministic template is sent as `generated` with `fallbackUsed` / `fallbackReason` and
    `model: "template"`. A slow or missing LLM is not a reason to invalidate a correct score.
  - **`failed` only when the event cannot be explained at all:** `INVALID_EVENT` (unreadable payload, breakdown not
    matching the score, wrong event type) or `INTERNAL_ERROR` (a bug, logged). A message without `event_id`,
    `user_id` or `resultVersion` cannot be answered and is logged and skipped.
  - Offsets are committed only after the insight was published; a failed publish is retried with backoff and the
    explanation is not computed again.
  - **Dedupe is an in-memory LRU of 10,000 event ids** (`ProcessedEvents`), because the AI service owns no table for
    it (`ai_db` is reserved for RAG). After a restart a redelivered event can be explained twice. This is harmless:
    the second insight carries the same `resultVersion`, and IQ ignores it because the saga is no longer pending.

## Consequences
- The score never waits for the LLM, and a lost or late answer cannot overwrite a newer result.
- A failed explanation is a visible state (`INVALIDATED` + an event for Notification or any other listener) instead
  of a result stuck in `PENDING_AI`.
- There is no timeout step yet: if the AI service is off while Kafka is on, results stay `PENDING_AI` until it comes
  back and consumes the backlog.
- Results calculated while Kafka was off have no saga row; `/latest` simply has no `aiStatus` for them.
- The AI's dedupe is not durable; if a duplicate ever has a cost (e.g. a paid model), it needs a table in `ai_db`.
- Verified in IQ by unit tests (`AiSagaTests`) and a Testcontainers test in which the AI's answer for the
  calculated `resultVersion` completes the saga and `/latest` shows it; on the AI side by `test_kafka_insights.py`.
