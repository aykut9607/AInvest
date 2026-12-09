# ADR-0009: Redis cache-aside for the latest IQ result

**Status:** Accepted
**Date:** 2026-12-08

## Context
`GET /api/financial-iq/{userId}/latest` is the most read endpoint of the system. The web panel reads it, and so does
almost every AI call (coach, assistant, warnings, trend, portfolio explanation) and Portfolio's stale check. Each read
runs `usp_GetLatestIqResult` on SQL Server, now with a join to the saga state (ADR-0008). The result changes rarely:
only when the profile is saved or the AI saga moves. `docker-compose.yml` has had a Redis container since the start,
unused. The rule of ADR-0007 applies here too: a new piece of infrastructure must not become a hard dependency of the
REST path, CI or the smoke test.

## Decision
- **Cache-aside in Financial IQ** (`Infrastructure/Caching/RedisLatestResultCache.cs`, used by
  `FinancialIqQueryManager.GetLatestAsync`): read the key `financial-iq:latest:{userId}`; on a miss read SQL Server and
  store the response DTO as JSON with a TTL. "Not found" is not cached, so a user's first calculation shows up at once.
- **Invalidate on every write, TTL as the safety net.** The key is deleted after every save of the user's result
  (REST `calculate` and the profile event), when a profile event is consumed (even one that cannot be scored), and
  after an applied saga step (`aiStatus` / `aiExplanation` are part of the response). A failed save does not
  invalidate, because nothing changed. `LatestTtlSeconds` = 600 only limits how long an entry can be wrong if a
  delete was missed while Redis was unreachable.
- **Redis is an optimisation, never a dependency.** Every Redis error (connection, timeout, an entry that no longer
  deserializes) is logged and treated as a miss or a no-op, so the request falls through to SQL Server.
  `AbortOnConnectFail = false` lets the service start and keep answering while Redis is down; connect timeout 2 s and
  500 ms sync/async timeouts bound the cost of a dead Redis per request.
- **Off by default.** `Redis:Enabled = false` registers `NoLatestResultCache` (always a miss): `/latest` reads SQL
  Server exactly as before. CI and the compose smoke test do not enable it.
- **Redis runs as a pure cache:** no persistence (`--save ""`, `--appendonly no`), `--maxmemory 128mb` with
  `allkeys-lru`, a healthcheck; 16 GB machines start it only when needed.
- **Only `/latest` is cached.** `/history` (paged, read rarely) and the scoring rules stay on SQL Server.
- **Gateway rate limiting stays in memory** (ASP.NET Core fixed-window limiter: login per IP, `/ai` per user). There
  is one gateway instance, so an in-process counter is exact and costs nothing per request. Moving it to Redis would
  put Redis in front of every login and AI call and force a fail-open or fail-closed choice when Redis is down. A
  shared counter becomes necessary only when the gateway runs as several instances; then the limiter partitions move
  to Redis.

## Consequences
- A cached `/latest` costs one Redis round trip instead of a stored procedure; a stopped Redis only makes `/latest`
  a little slower, it never fails a request (`LatestResultCacheTests.RedisDown_IsAMiss_NotAnError`).
- Correctness depends on every write path calling `InvalidateAsync`. A new write path that forgets it serves a stale
  result for up to the TTL; the unit tests cover the current paths (save with and without Kafka, consumed profile
  event, saga step, failed save).
- With several IQ instances the scheme still works (the key is shared), but the in-memory rate limits of the gateway
  would not; that is the trigger for revisiting the second half of this decision.
- No numbers yet for the hit rate or the latency gain; they belong on the Phase 6 dashboards (ADR-0010).
