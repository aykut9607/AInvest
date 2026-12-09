# AI / RAG service (FastAPI, :8001)

Code computes, the model only phrases. Every generated text passes the language check, the advice check (no buy/sell
orders or promises, also without numbers) and the number check; otherwise the deterministic template is shown and
`fallbackUsed` / `fallbackReason` say why. Setup and endpoints: repo-root `CLAUDE.md` 5.6 and 6.4.5; settings:
`.env.example`.

- **Warnings, one owner per question (8 Dec):** `GET /ai/insights/warnings` keeps only the IQ-specific alerts
  (emergency fund, installments, total debt, expenses, savings rate, impatience, score drop). The monthly deficit, the
  day the cash runs out, payments due and the spending limit come from the Notification Service; the coach explains
  them with `GET /ai/explain-alerts`. The response shape of the warnings did not change.
- **Exchange rates:** the assistant answers "dolar kaç", "euro ne kadar" from the Market Data Service through the
  gateway (`/api/market/fx/latest`, then `/api/market/fx`); no rate → "Şu an kura ulaşamıyorum".
- **Tools mode** (8B model) runs only with `ASSISTANT_TOOLS_ENABLED=true`; a client's `"mode": "tools"` is otherwise
  answered in router mode.
- **Kafka** (`KAFKA_ENABLED=true`, off by default): `messaging/` consumes `financial-iq.calculated.v1` and publishes
  `ai.insight.generated.v1` or `ai.insight.failed.v1` (`INVALID_EVENT`, `INTERNAL_ERROR`), key = `user_id`.
  Decision (8 Dec): when Ollama is down the coach's deterministic template is still a correct explanation, so it is
  published as `generated` with `model: "template"` and `fallbackReason: "LLM_UNAVAILABLE"`, not as `failed`. Duplicates are skipped with an in-memory LRU of event ids (the service owns no
  database yet). After a restart a redelivered event can be answered twice; the second insight carries the same
  `iqEventId` and `resultVersion`, so Financial IQ only stores the same state again.
- **OpenTelemetry** (`core/telemetry.py`, like Portfolio): only when `OTEL_EXPORTER_OTLP_ENDPOINT` is set; service
  name `ai-rag-service`. FastAPI and httpx (gateway, Ollama) are instrumented; Kafka has manual consumer / producer
  spans with `ainvest.correlation_id`, and the insight carries `traceparent` in its headers.
- **OpenAPI:** `contracts/openapi/ai-rag-service.yaml` is generated from `app.openapi()`;
  `tests/test_openapi_contract.py` fails when it differs (regenerate with `OPENAPI_WRITE=1`).

Tests: `.\venv\Scripts\python.exe -m pytest` (fake model, fake gateway, fake Kafka; no Ollama, no broker).
