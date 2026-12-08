"""OpenTelemetry is switched on only by a collector address (core/telemetry.py)."""

import io

from fastapi import FastAPI
from fastapi.testclient import TestClient
from opentelemetry.exporter.otlp.proto.http import metric_exporter, trace_exporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from opentelemetry.sdk.metrics.export import ConsoleMetricExporter
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from core import telemetry

TRACE_ID = "ab" * 16


def _app() -> FastAPI:
    app = FastAPI()

    @app.get("/ping")
    def ping():
        return {"ok": True}

    return app


def test_without_a_collector_nothing_is_set_up(monkeypatch):
    monkeypatch.delenv("OTEL_EXPORTER_OTLP_ENDPOINT", raising=False)
    app = _app()

    assert telemetry.setup_telemetry(app) is False
    assert not getattr(app, "_is_instrumented_by_opentelemetry", False)


def test_with_a_collector_the_callers_trace_is_continued(monkeypatch):
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://otel-collector.test:4318")
    # the OTLP exporters are swapped for in-memory ones: nothing is sent, the spans can be read
    spans = InMemorySpanExporter()
    monkeypatch.setattr(trace_exporter, "OTLPSpanExporter", lambda: spans)
    monkeypatch.setattr(metric_exporter, "OTLPMetricExporter", lambda: ConsoleMetricExporter(out=io.StringIO()))
    app = _app()
    try:
        assert telemetry.setup_telemetry(app) is True

        response = TestClient(app).get("/ping", headers={"traceparent": f"00-{TRACE_ID}-{'cd' * 8}-01"})
        from opentelemetry import trace
        trace.get_tracer_provider().force_flush()

        assert response.json() == {"ok": True}
        server = [s for s in spans.get_finished_spans() if s.kind == trace.SpanKind.SERVER]
        assert server, "no server span"
        assert {format(s.context.trace_id, "032x") for s in server} == {TRACE_ID}
    finally:
        FastAPIInstrumentor.uninstrument_app(app)
        HTTPXClientInstrumentor().uninstrument()
