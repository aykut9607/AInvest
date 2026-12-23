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
- **RAG** (`RAG_ENABLED=true`, off by default; 13 Dec): the assistant's FAQ search (`rag/`) fuses the keyword
  search with vector similarity. The FAQ (`rag/faq.py`, 35 entries: the scoring rules and how the platform's
  features work) is embedded by a local Ollama model (`embeddinggemma`, 768 dimensions, Turkish included) into
  `rag_documents` in `ai_db`, searched by cosine distance through an HNSW index (pgvector 0.8). At start-up a
  background thread embeds only new or changed entries (hash of text + model); by hand: `python -m rag.indexer`.
  Fusion: reciprocal rank fusion; a vector hit counts at similarity ≥ 0.40, a keyword hit only at ≥ 0.25 (filters
  stem matches like "nerede"/"nereden"). With RAG on, a question no intent claims goes to the FAQ when the search
  finds an entry by meaning. Embedding model or database down → keywords only, the vector side is retried after
  30 s; `/health` → `rag`: `off | indexing | ready | unavailable`.
  Measured with `python -m scripts.rag_eval` on 63 labelled questions worded without the FAQ's words + 10 off-topic
  ones (`scripts/rag_questions.json`, results `scripts/rag_eval_embeddinggemma.json`):

  | Method | hit@1 | hit@2 | MRR | off-topic answered |
  |---|---|---|---|---|
  | keyword (before) | 0.70 | 0.79 | 0.77 | 0.30 |
  | vector only (≥ 0.40) | 0.83 | 0.86 | 0.85 | 0.00 |
  | **hybrid** (0.40 / 0.25) | **0.90** | **0.92** | **0.92** | **0.00** |

  Median latency: embedding 41 ms, pgvector search 25 ms. `localhost` → `127.0.0.1` in the defaults: on Windows
  `localhost` tried IPv6 first and every Ollama / gateway call waited ~2 s (embedding 2,470 ms → 41 ms with a pooled
  client). Integration test against the real pieces: `$env:AINVEST_INTEGRATION_TESTS="1"`,
  `tests/test_rag_integration.py` (own table, dropped afterwards).
- **OpenAPI:** `contracts/openapi/ai-rag-service.yaml` is generated from `app.openapi()`;
  `tests/test_openapi_contract.py` fails when it differs (regenerate with `OPENAPI_WRITE=1`).

Tests: `.\venv\Scripts\python.exe -m pytest` (fake model, fake gateway, fake Kafka, fake embedder and vector store;
no Ollama, no broker, no database).

## News sentiment (research, not used by any endpoint)

Question: does the mood of the market news say anything about BTC's next days? `sentiment/model.py` is a Naive Bayes over
words and word pairs (positive / negative / unclear), trained on 10,826 hand-labelled Turkish market messages (Nov 2023 -
Dec 2026). The oldest 80 % trains it, the newest 20 % tests it; a second channel it never saw is another test. Numbers:
`sentiment/report.json`.

| Test | Messages | Model | Word list | Always the most common class |
|---|---|---|---|---|
| Later messages, same channel | 2,166 | 61.6 % | 44.6 % | 46.4 % |
| Other channel | 2,351 | 58.1 % | 47.6 % | 42.4 % |

When a good or bad message gets a side at all, the side is right in 71 % (same channel) and 79 % (other channel).

Backtest: the daily index (positive - negative) / (positive + negative), averaged over 3 days, against BTC's next 3, 5 and
10 days. p comes from the same series shifted in 7-day blocks.

| Labels | Days | 3 days | 5 days | 10 days |
|---|---|---|---|---|
| Model, only messages after its training period | 190 | +0.12 (p 0.36) | +0.12 (p 0.23) | +0.16 (p 0.39) |
| Hand labels | 549 | -0.08 (p 0.12) | -0.12 (p 0.05) | -0.10 (p 0.16) |

No reliable relation: no p is below 0.05, and the two rows even have opposite signs. So the news mood is not a signal in the
4.4 engine and is not shown as a forecast. Limits: one main source, and the hand labels over-sample
the weeks around market tops and bottoms.

Run again (the news texts are not in git): `python -m sentiment.research all --data <folder with the news files>`.
