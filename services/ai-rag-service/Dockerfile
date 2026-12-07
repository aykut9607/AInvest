# syntax=docker/dockerfile:1
# AI / RAG (FastAPI, :8001). Build context: services/ai-rag-service
#   docker build -t ainvest/ai-rag-service services/ai-rag-service
# Settings by environment (core/config.py): GATEWAY_BASE_URL, OLLAMA_BASE_URL, OLLAMA_MODEL, LLM_ENABLED, ...
# Ollama is not in the image; without it every answer falls back to the code's template (fallbackReason LLM_UNAVAILABLE).

FROM python:3.13-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
RUN useradd --system --uid 10001 app
USER app
EXPOSE 8001
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
