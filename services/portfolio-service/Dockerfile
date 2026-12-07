# syntax=docker/dockerfile:1
# Portfolio (FastAPI, :8084, Postgres portfolio_db). Build context: services/portfolio-service
#   docker build -t ainvest/portfolio-service services/portfolio-service
# Settings by environment (core/config.py): PORTFOLIO_DATABASE_URL (required), PORTFOLIO_FINANCE_BASE_URL, PORTFOLIO_IQ_BASE_URL.
# On start it brings portfolio_db to the newest Alembic revision, then serves. The live 4.4 engine (signals/live/run_v1.py)
# is a separate process and is not started here; the API reads the ledger it writes.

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
EXPOSE 8084
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn main:app --host 0.0.0.0 --port 8084"]
