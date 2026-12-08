# ADR-0010: Observability with OpenTelemetry, one collector, Tempo, Prometheus and Grafana

**Status:** Accepted
**Date:** 2026-12-08

## Context
One click in the app becomes a chain of calls: web → gateway → Finance → IQ, or gateway → AI → gateway → Finance/IQ,
or gateway → Portfolio → Finance/IQ. The chain crosses four languages (.NET, Java, Python and TypeScript in the
browser). Until Phase 6 the only link between the services' logs was the `X-Correlation-ID` that the gateway passes on.
Three questions could not be answered:

- Where did a slow request spend its time?
- Which service returned the 502?
- How often does a service fail?

The machines have 16 GB of RAM, everything has to be free and run locally, and the services must not depend on a
particular backend.

## Decision
- **OpenTelemetry (OTLP) is the only interface between the services and the monitoring stack.** Each service exports
  spans and metrics over OTLP/HTTP to one **OpenTelemetry Collector** (`otel-collector:4318`). Only the collector
  knows where the data goes, so a backend can be replaced without touching a service.
  - **.NET** (gateway; Finance and IQ follow): OpenTelemetry .NET SDK, ASP.NET Core and HttpClient instrumentation
    (`Observability/Telemetry.cs`).
  - **Spring** (Identity, Notification, Market Data): Micrometer Observation bridged to OpenTelemetry
    (`micrometer-tracing-bridge-otel`) and the OTLP span exporter. Metrics go out through `micrometer-registry-otlp`,
    in seconds with histogram buckets, so that the dashboard queries and p95 work the same for every service.
  - **Python** (Portfolio; AI follows): OpenTelemetry SDK with FastAPI and httpx instrumentation (`core/telemetry.py`),
    using the stable HTTP metric names (`http.server.request.duration`), the same names as .NET.
- **W3C Trace Context** (`traceparent`) on every call. Each service continues the trace of the incoming call and
  passes it on with its outgoing calls, so one trace runs through the gateway and the services. The gateway also
  writes the request's `X-Correlation-ID` on its span as `correlation.id`. A user, a log line or an error response
  that shows the id is therefore enough to find the whole trace.
- **Backends:**
  - **Tempo** stores the traces. Its metrics generator also turns them into the service graph and into span metrics.
  - **Prometheus** stores the metrics: the collector's `:8889` endpoint, plus Tempo's remote write.
  - **Grafana** has two provisioned dashboards, both kept as JSON in the repository:
    - "Servisler (RED)": rate, 5xx share and p95 per service, calls between services, the slowest endpoints;
    - "İzler": service map, the metrics derived from the traces, and trace search by correlation id or by duration.
  - Versions are pinned. Grafana is pinned to 12.4.17, because the service-map panel is empty on 13.4.
- **Export is off unless a collector is configured:**
  - Spring: `MANAGEMENT_OTLP_TRACING_ENDPOINT` and `MANAGEMENT_OTLP_METRICS_EXPORT_ENABLED`;
  - .NET and Python: `OTEL_EXPORTER_OTLP_ENDPOINT`.

  `docker-compose.observability-apps.yml` sets these variables. Without them a service still creates spans
  (trace ids appear in the Spring log lines), but nothing leaves the process. Local `dotnet run`, `mvnw` and
  `uvicorn`, and every unit test, behave as before.
- **Sampling 100 %.** The traffic is a demo's traffic. At production volume this becomes a ratio, or tail sampling in
  the collector.
- **Not in this phase:**
  - log shipping (Loki): the logs stay in the containers and in Identity's ECS file, and correlate by trace id and
    correlation id;
  - database spans (the SqlClient / Npgsql instrumentations are optional);
  - alerting rules.

## Consequences
- The question "where did the time go?" has a picture: the gateway → AI trace shows the LLM call as its own span.
- Small cost per service: three Maven dependencies, four NuGet packages, four Python packages, and one setup call.
  The monitoring stack adds four containers. They are started only with the two observability compose files, never
  by default (the 16 GB limit).
- Each service owner adds the setup to their own service (the folder ownership rule). Finance, IQ and AI get the same
  two files as the gateway and Portfolio; until then their part of a trace is missing, and the chain shows only the
  gateway's forwarded call.
- One more thing to keep in step: a new service has to call the setup and get the environment variables in the
  observability override. Otherwise it is invisible in the service map.
