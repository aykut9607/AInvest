"""The AI's saga step with a fake producer and consumer: no Kafka, no Ollama."""

import asyncio
import json
import re
from types import SimpleNamespace

import pytest

from messaging.insights import CALCULATED, FAILED, GENERATED, InsightWorker, ProcessedEvents, insight_for
from tests.conftest import MEDIUM, V3_LOW, FakeModel

UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$")
OCCURRED_AT = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$")
GOOD = "Finansal IQ skorun 100 üzerinden 55. Nakit rezervini güçlendirmelisin."


def calculated(result: dict = MEDIUM, event_id: str = "1c2d3e4f-5a6b-4c7d-8e9f-0a1b2c3d4e5f", **changes) -> dict:
    """A financial-iq.calculated.v1 like the IQ outbox publishes it (contracts/events example)."""
    event = {
        "event_id": event_id, "event_type": CALCULATED, "occurred_at": "2026-12-08T10:00:00.1234567Z",
        "user_id": "3f2b8c1e-5d4a-4e6b-9c7d-1a2b3c4d5e6f", "correlation_id": "c0ffee00-1234-4abc-8def-0123456789ab",
        "payload": {"resultId": "r-1", **result, "scoringVersion": result["factorBreakdown"]["version"],
                    "resultVersion": 4012, "calculatedAt": "2026-12-08T10:00:00Z", "causeEventId": None},
    }
    event.update(changes)
    return event


class FakeProducer:
    def __init__(self, fail_times: int = 0):
        self.sent: list[dict] = []
        self._fail = fail_times

    async def send_and_wait(self, topic, value, key, headers):
        if self._fail:
            self._fail -= 1
            raise ConnectionError("broker down")
        self.sent.append({"topic": topic, "value": json.loads(value), "key": key, "headers": dict(headers)})


class FakeConsumer:
    """Async iterator of messages like aiokafka's ConsumerRecord (only .value is read) + commit count."""

    def __init__(self, values):
        self._values = list(values)
        self.commits = 0

    def __aiter__(self):
        return self

    async def __anext__(self):
        if not self._values:
            raise StopAsyncIteration
        value = self._values.pop(0)
        return SimpleNamespace(value=value if isinstance(value, bytes) else json.dumps(value).encode())

    async def commit(self):
        self.commits += 1


def _worker(producer, model=None, **kwargs) -> InsightWorker:
    return InsightWorker(producer, lambda: model, retry_seconds=0, **kwargs)


# --- one event --------------------------------------------------------------------------------------------------------
def test_generated_insight_has_the_envelope_and_the_result_it_answers():
    out = insight_for(calculated(), FakeModel(GOOD))
    assert out.topic == GENERATED and out.key == "3f2b8c1e-5d4a-4e6b-9c7d-1a2b3c4d5e6f"
    v = out.value
    assert set(v) == {"event_id", "event_type", "occurred_at", "user_id", "correlation_id", "payload"}
    assert UUID.match(v["event_id"]) and OCCURRED_AT.match(v["occurred_at"]) and v["event_type"] == GENERATED
    assert v["correlation_id"] == "c0ffee00-1234-4abc-8def-0123456789ab"            # copied along the chain
    assert v["payload"] == {"iqEventId": "1c2d3e4f-5a6b-4c7d-8e9f-0a1b2c3d4e5f", "resultVersion": 4012,
                            "explanation": GOOD, "model": "fake-model", "numbersVerified": True,
                            "fallbackUsed": False, "fallbackReason": None}


def test_template_answer_is_a_success_not_a_failure():
    # Ollama down (or a rejected text): the coach's deterministic template is still a correct explanation
    out = insight_for(calculated(V3_LOW), FakeModel(error=True))
    assert out.topic == GENERATED
    assert out.value["payload"]["model"] == "template" and out.value["payload"]["fallbackReason"] == "LLM_UNAVAILABLE"
    assert out.value["payload"]["explanation"].startswith("Finansal IQ skorun 100 üzerinden 27")
    assert insight_for(calculated(), None).value["payload"]["fallbackUsed"] is True    # LLM_ENABLED=false


@pytest.mark.parametrize("change", [
    lambda e: e["payload"].update(score=90),                                     # factors add up to 55
    lambda e: e["payload"].update(segment="SUPER"),
    lambda e: e["payload"]["factorBreakdown"].update(factors={"RiskAlignment": 55}),
    lambda e: e.update(event_type="finance.profile.updated.v1"),
])
def test_unreadable_result_is_a_failed_insight(change):
    event = calculated()
    event["payload"]["factorBreakdown"] = dict(event["payload"]["factorBreakdown"])
    change(event)
    out = insight_for(event, FakeModel(GOOD))
    assert out.topic == FAILED and out.key == event["user_id"]
    assert out.value["payload"] == {"iqEventId": event["event_id"], "resultVersion": 4012, "reason": "INVALID_EVENT"}


def test_unexpected_error_is_a_failed_insight(monkeypatch):
    import messaging.insights as insights

    def broken(*_):
        raise RuntimeError("bug")
    monkeypatch.setattr(insights, "explain", broken)
    assert insight_for(calculated(), FakeModel(GOOD)).value["payload"]["reason"] == "INTERNAL_ERROR"


@pytest.mark.parametrize("event", [
    "not an object", {"event_type": CALCULATED}, calculated(user_id=""),
    calculated(payload={"score": 55}),                                           # no resultVersion to answer with
])
def test_event_that_cannot_be_answered_is_skipped(event):
    assert insight_for(event, FakeModel(GOOD)) is None


def test_a_missing_or_unsafe_correlation_id_gets_a_new_one():
    out = insight_for(calculated(correlation_id="bad id with spaces"), FakeModel(GOOD))
    assert UUID.match(out.value["correlation_id"])


# --- the worker -------------------------------------------------------------------------------------------------------
def test_worker_publishes_keyed_by_user_with_headers():
    producer = FakeProducer()
    asyncio.run(_worker(producer, FakeModel(GOOD)).handle(json.dumps(calculated()).encode()))
    [sent] = producer.sent
    assert sent["topic"] == GENERATED and sent["key"] == b"3f2b8c1e-5d4a-4e6b-9c7d-1a2b3c4d5e6f"
    assert sent["headers"]["event_type"] == GENERATED.encode()
    assert sent["headers"]["event_id"] == sent["value"]["event_id"].encode()


def test_the_same_event_twice_is_explained_once():
    producer, model = FakeProducer(), FakeModel(GOOD)
    consumer = FakeConsumer([calculated(), calculated()])
    asyncio.run(_worker(producer, model).run(consumer))
    assert len(producer.sent) == 1 and len(model.calls) == 1
    assert consumer.commits == 2                    # the duplicate is acknowledged, not left behind


def test_a_failed_publish_is_retried_without_explaining_again():
    producer, model = FakeProducer(fail_times=2), FakeModel(GOOD)
    consumer = FakeConsumer([calculated()])
    asyncio.run(_worker(producer, model, max_retry_seconds=0).run(consumer))
    assert len(producer.sent) == 1 and len(model.calls) == 1 and consumer.commits == 1


def test_garbage_message_is_skipped_and_committed():
    producer = FakeProducer()
    consumer = FakeConsumer([b"{not json", calculated(event_id="5b6c7d8e-9f0a-4b1c-8d2e-3f4a5b6c7d8e")])
    asyncio.run(_worker(producer, FakeModel(GOOD)).run(consumer))
    assert [s["topic"] for s in producer.sent] == [GENERATED] and consumer.commits == 2


def test_processed_events_forget_the_oldest():
    processed = ProcessedEvents(capacity=2)
    for event_id in ("a", "b"):
        processed.add(event_id)
    assert "a" in processed                         # a is now the most recent
    processed.add("c")
    assert "a" in processed and "b" not in processed and len(processed) == 2


def test_kafka_is_off_by_default(monkeypatch):
    from core.config import get_settings
    monkeypatch.delenv("KAFKA_ENABLED", raising=False)
    get_settings.cache_clear()
    try:
        settings = get_settings()
        assert settings.kafka_enabled is False and settings.kafka_bootstrap_servers == "localhost:9092"
    finally:
        get_settings.cache_clear()


def test_service_starts_and_stops_with_kafka_enabled_but_unreachable(monkeypatch):
    # the HTTP API never waits for the broker; port 1 refuses at once, the worker keeps retrying in the background
    from fastapi.testclient import TestClient

    from core.config import get_settings
    from main import app
    monkeypatch.setenv("KAFKA_ENABLED", "true")
    monkeypatch.setenv("KAFKA_BOOTSTRAP_SERVERS", "127.0.0.1:1")
    get_settings.cache_clear()
    try:
        with TestClient(app) as http:
            assert http.get("/health").json()["kafka"] is True
    finally:
        get_settings.cache_clear()
