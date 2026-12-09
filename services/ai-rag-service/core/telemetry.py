"""OpenTelemetry (Phase 6, ADR-0010), set up like the Portfolio Service's.

Every request is a span; the caller's W3C ``traceparent`` (sent on by the gateway) is continued, and the calls to the
gateway and to Ollama (httpx) are child spans that pass it on, so one trace runs gateway -> AI -> gateway -> Finance /
IQ / Notification. Kafka has no automatic instrumentation here: messaging/insights.py makes a consumer span per
financial-iq.calculated.v1 (continuing a ``traceparent`` header when the producer sent one) and a producer span per
insight, whose context goes out in the message headers. Both carry the event's correlation_id.

Only switched on when ``OTEL_EXPORTER_OTLP_ENDPOINT`` is set (docker-compose points it at the collector, e.g.
``http://otel-collector:4318``; the exporters add ``/v1/traces`` and ``/v1/metrics``). Locally and in the tests
nothing is set up and nothing leaves the process; the manual Kafka spans are then no-ops.
"""

import os

from fastapi import FastAPI

SERVICE_NAME = "ai-rag-service"
# health checks would bury the real requests
EXCLUDED_URLS = "health"


def setup_telemetry(app: FastAPI) -> bool:
    """Instruments the app when a collector is configured; returns whether it did."""
    if not os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT"):
        return False

    # the stable HTTP names (http.server.request.duration in seconds), the same as the .NET services and Portfolio
    os.environ.setdefault("OTEL_SEMCONV_STABILITY_OPT_IN", "http")

    # imported here: without a collector the service does not even load the SDK
    from opentelemetry import metrics, trace
    from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter
    from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
    from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
    from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
    from opentelemetry.sdk.metrics import MeterProvider
    from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
    from opentelemetry.sdk.resources import Resource
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor

    resource = Resource.create({"service.name": os.getenv("OTEL_SERVICE_NAME", SERVICE_NAME)})

    tracer_provider = TracerProvider(resource=resource)
    tracer_provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
    trace.set_tracer_provider(tracer_provider)

    reader = PeriodicExportingMetricReader(OTLPMetricExporter(), export_interval_millis=15_000)
    metrics.set_meter_provider(MeterProvider(resource=resource, metric_readers=[reader]))

    FastAPIInstrumentor.instrument_app(app, excluded_urls=EXCLUDED_URLS)
    HTTPXClientInstrumentor().instrument()
    return True
