"""AInvest AI / RAG service (FastAPI, :8001). Faz 3; CLAUDE.md section 8.

Endpoints (all under the gateway's /ai route):
  POST /ai/explain-financial-iq   coach: why the IQ is what it is              (body: score, segment, factorBreakdown)
  POST /ai/assistant/ask          assistant: questions about the user's data   (router or tools mode)
  GET  /ai/insights/warnings      rule-based alerts from the profile and the IQ history
  GET  /ai/explain-iq-trend       coach: how the score moved over time
  GET  /ai/explain-portfolio      coach: the Portfolio Service's proposal       (sample data until the service exists)
  GET  /ai/explain-alerts         coach: the Notification Service's alerts (payments, cash, spending limit)

Kafka (KAFKA_ENABLED=true, off by default): consumes financial-iq.calculated.v1 and publishes
ai.insight.generated.v1 / ai.insight.failed.v1 (messaging/).

RAG (RAG_ENABLED=true, off by default): the assistant's FAQ search adds pgvector similarity in ai_db to the keyword
search (rag/).
"""

import logging
import threading
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from adapters.gateway import GatewayDenied, GatewayUnavailable
from api.routers import assistant, explain, insights
from core.config import get_settings
from core.telemetry import setup_telemetry
from rag import retriever

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(_: FastAPI):
    settings = get_settings()
    kafka = None
    if settings.kafka_enabled:
        # off by default, so tests, CI and the compose smoke test run exactly as without Kafka
        from messaging.kafka import KafkaInsightService
        kafka = KafkaInsightService(settings)
        kafka.start()
    if settings.rag_enabled:
        # off by default for the same reason; on: index the FAQ in the background, search by keywords meanwhile
        from rag.embeddings import OllamaEmbedder
        from rag.store import PgVectorStore
        semantic = retriever.SemanticSearch(
            PgVectorStore(settings.ai_db_url, settings.ai_db_password),
            OllamaEmbedder(settings.ollama_base_url, settings.embedding_model, settings.embedding_timeout_seconds),
            settings.rag_min_similarity, settings.rag_keyword_floor)
        retriever.configure(semantic)
        threading.Thread(target=semantic.index, name="rag-index", daemon=True).start()
    try:
        yield
    finally:
        retriever.configure(None)
        if kafka is not None:
            await kafka.stop()


app = FastAPI(
    title="AInvest AI / RAG Service",
    version="0.4.0",
    description=(
        "Coach and assistant for the Financial IQ: code computes every number, a local model (Ollama) only phrases "
        "it, and every text passes a language, advice and number check with a deterministic fallback "
        "(fallbackUsed / fallbackReason). Reached only through the edge gateway (/ai/**) with a bearer token; the "
        "user's data is read back through the gateway with the same token. Errors: { message }."
    ),
    # the document is contracts/openapi/ai-rag-service.yaml (tests/test_openapi_contract.py keeps it equal)
    servers=[{"url": "http://localhost:5000", "description": "Edge gateway (the only way in)"}],
    lifespan=lifespan,
)
# OpenTelemetry only when OTEL_EXPORTER_OTLP_ENDPOINT is set (core/telemetry.py)
setup_telemetry(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# the error body every AInvest service uses: { "message": ... } (validation errors keep FastAPI's 422 body)
@app.exception_handler(HTTPException)
def http_error(_: Request, error: HTTPException) -> JSONResponse:
    return JSONResponse(status_code=error.status_code, content={"message": error.detail})


@app.exception_handler(GatewayDenied)
def gateway_denied(_: Request, error: GatewayDenied) -> JSONResponse:
    status = 403 if str(error) == "403" else 401
    return JSONResponse(status_code=status, content={"message": "The gateway refused the token for this data."})


@app.exception_handler(GatewayUnavailable)
def gateway_unavailable(_: Request, error: GatewayUnavailable) -> JSONResponse:
    # a service behind the gateway is down: 502, like Finance does when IQ is down
    return JSONResponse(status_code=502, content={"message": "User data is unavailable right now."})


@app.get("/health")
def health():
    settings = get_settings()
    return {
        "service": "AI / RAG Service",
        "status": "Healthy",
        "llm": settings.ollama_model if settings.llm_enabled else "disabled (templates only)",
        "assistantMode": settings.assistant_mode if settings.assistant_tools_enabled else "router",
        "toolsEnabled": settings.assistant_tools_enabled,
        "toolsModel": settings.assistant_tools_model,
        "portfolioSource": settings.portfolio_source,
        "kafka": settings.kafka_enabled,
        # off | indexing | ready | unavailable (FAQ search falls back to keywords unless ready or indexing)
        "rag": retriever.rag_state(),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


app.include_router(explain.router)
app.include_router(assistant.router)
app.include_router(insights.router)
