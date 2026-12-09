"""OpenTelemetry is switched on only by a collector address (core/telemetry.py); the Kafka spans are manual."""

import asyncio
import io
import json

from fastapi import FastAPI
from fastapi.testclient import TestClient
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http import metric_exporter, trace_exporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from opentelemetry.sdk.metrics.export import ConsoleMetricExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

import messaging.insights as insights
from core import telemetry
from tests.conftest import FakeModel
from tests.test_kafka_insights import GOOD, FakeProducer, calculated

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
        trace.get_tracer_provider().force_flush()
        assert response.json() == {"ok": True}
        server = [s for s in spans.get_finished_spans() if s.kind == trace.SpanKind.SERVER]
        assert server, "no server span"
        assert {format(s.context.trace_id, "032x") for s in server} == {TRACE_ID}
    finally:
        FastAPIInstrumentor.uninstrument_app(app)
        HTTPXClientInstrumentor().uninstrument()


def test_kafka_spans_continue_the_producers_trace_and_carry_the_correlation_id(monkeypatch):
    # a provider of its own (not the global one), so this test does not depend on the order of the others
    exporter = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    monkeypatch.setattr(insights, "_tracer", provider.get_tracer("test"))
    producer = FakeProducer()
    worker = insights.InsightWorker(producer, lambda: FakeModel(GOOD), retry_seconds=0)

    asyncio.run(worker.handle(json.dumps(calculated()).encode(),
                              [("traceparent", f"00-{TRACE_ID}-{'cd' * 8}-01".encode())]))

    spans = {s.kind: s for s in exporter.get_finished_spans()}
    consumer, publish = spans[trace.SpanKind.CONSUMER], spans[trace.SpanKind.PRODUCER]
    assert consumer.name == "financial-iq.calculated.v1 process" and publish.name == "ai.insight.generated.v1 publish"
    assert format(consumer.context.trace_id, "032x") == TRACE_ID and publish.parent.span_id == consumer.context.span_id
    assert consumer.attributes["ainvest.correlation_id"] == "c0ffee00-1234-4abc-8def-0123456789ab"
    assert consumer.attributes["messaging.message.id"] == calculated()["event_id"]
    # the insight carries the trace on, for Financial IQ to continue
    traceparent = producer.sent[0]["headers"]["traceparent"].decode()
    assert traceparent.split("-")[1] == TRACE_ID and traceparent.split("-")[2] == format(publish.context.span_id, "016x")
