# ADR-0011: Docker images, one compose stack and path-filtered CI

**Status:** Accepted
**Date:** 2026-12-08

## Context
Nine services in four languages (.NET, Java, Python, TypeScript) have to build, test and run the same way on two
16 GB Windows laptops, in GitHub Actions and on one small server. Until Phase 7 every service was started by hand
(`dotnet run`, `mvnw`, `uvicorn`), so "it works on my machine" was the only end-to-end check, and nothing stopped a
red change from reaching `main`.

## Decision
- **One multi-stage Dockerfile per service.** The build stage has the SDK, the runtime stage only the runtime
  (`aspnet:10.0`, `temurin:21-jre`, `python:3.13-slim`, `nginx` for the web app) and runs as a non-root user.
  Finance and IQ have a second target, `migrations`: an EF Core migration bundle that runs once before the service,
  so schema changes still go only through migrations (never `EnsureCreated`, never by hand).
- **Compose files that add up instead of one big file:** `docker-compose.yml` (databases and brokers),
  `docker-compose.apps.yml` (the services), `docker-compose.observability.yml` (collector, Tempo, Prometheus, Grafana)
  and `docker-compose.observability-apps.yml` (points the services at the collector). Each machine starts only what
  its task needs (the 16 GB limit). Only the gateway (5000) and the web app (5173) are published: inside the network
  the services reach each other by name, so the gateway stays the only way in, as in production.
- **Ollama stays on the host** (`host.docker.internal`); with `LLM_ENABLED=false` the AI answers with its templates,
  which is what CI uses.
- **CI = GitHub Actions with a path filter.** A change runs only the jobs of the folders it touches (.NET, Identity
  and Notification with a Postgres service, Market Data, AI, Portfolio, web, mobile typecheck, contracts), plus the
  image builds and a **compose smoke test**: the whole stack is built, started and checked end to end through the
  gateway (`.github/scripts/smoke.py`: demo users, profile, IQ, portfolio, notifications, AI, and the 401/403/404
  guards). One aggregate job, **"CI passed"**, is the only required check of `main`'s branch protection, so a
  skipped job counts as passed and a failed one blocks the merge.
- **Image tag = git SHA**, `dev` locally. Images are not pushed to a registry: nothing deploys from CI yet.
- **The 4.4 engine runs on its own server** (Hetzner, one compose file there: Postgres, the engine, Caddy with basic
  auth and HTTPS for the ledger page). It does not share a database with the local stack.

## Consequences
- A new developer needs Docker and nothing else to run the whole system; the services' own `dotnet run` / `mvnw` /
  `uvicorn` paths still work for day-to-day debugging.
- The smoke test takes 15-20 minutes in CI (nine images from scratch); it runs on every push to `main` and on PRs
  that touch services, apps, compose files or infra.
- No registry and no automatic deployment: the server is updated by hand (`git pull` + `docker compose up -d --build`).
  If the backend has to be online for the Play Store, the same images go to the same server.
- Secrets in the compose files are local development defaults only; the server keeps its own in an `.env` that is
  not in the repo.
