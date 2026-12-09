"""The AI's step of the IQ saga (contracts/events, v1 draft): financial-iq.calculated.v1 in, an insight out.

  financial-iq.calculated.v1 ──► explain (the same coach as POST /ai/explain-financial-iq) ──►
      ai.insight.generated.v1   an explanation, the model's or the deterministic template's (a template is a
                                success: fallbackUsed / fallbackReason say why, model is "template")
      ai.insight.failed.v1      the event cannot be explained at all: INVALID_EVENT (payload unreadable, breakdown not
                                matching the score, wrong event type) or INTERNAL_ERROR (a bug; logged)

No user token is needed: the event carries score, segment and factorBreakdown, which is all the coach reads (the
REST endpoint gets the same three fields). Message key = user_id, so one user's insights stay in order.

Idempotency: an in-memory LRU of processed event ids. The AI service owns no database yet (ai_db is for RAG), so
after a restart a redelivered event can be explained twice. That is harmless: the second insight carries the same
iqEventId and resultVersion, so Financial IQ only writes the same state again (and ignores an older resultVersion).
Offsets are committed only after the insight was published (at-least-once).
"""

import asyncio
import json
import logging
import re
import uuid
from collections import OrderedDict
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Callable, Protocol

from opentelemetry import propagate, trace
from opentelemetry.trace import SpanKind, Status, StatusCode
from pydantic import ValidationError

from adapters.llm import ChatModel
from schemas.explain import ExplainRequest
from services.explainer import explain

log = logging.getLogger("ai.kafka")

CALCULATED = "financial-iq.calculated.v1"
GENERATED = "ai.insight.generated.v1"
FAILED = "ai.insight.failed.v1"
_CORRELATION = re.compile(r"^[A-Za-z0-9._-]{1,64}$")
# manual Kafka spans (core/telemetry.py): a no-op tracer until a collector is configured
_tracer = trace.get_tracer("ai-rag-service.kafka")


def _span_attributes(topic: str, operation: str, event_id: Any, correlation_id: Any) -> dict:
    attributes = {"messaging.system": "kafka", "messaging.destination.name": topic, "messaging.operation.type": operation}
    if isinstance(event_id, str):
        attributes["messaging.message.id"] = event_id
    if correlation_id:
        # the same id the gateway logs as X-Correlation-ID, so a trace can be found from a log line
        attributes["ainvest.correlation_id"] = str(correlation_id)
    return attributes


def _carrier(headers: Any) -> dict[str, str]:
    """Kafka headers (name, bytes) as a W3C propagation carrier; anything unreadable is left out."""
    carrier = {}
    for item in headers or []:
        try:
            name, value = item
            carrier[str(name).lower()] = value.decode("utf-8") if isinstance(value, (bytes, bytearray)) else str(value)
        except (TypeError, ValueError, UnicodeDecodeError):
            continue
    return carrier


class ProcessedEvents:
    """Bounded memory of the event ids already answered (least recently seen dropped first)."""

    def __init__(self, capacity: int = 10_000):
        self._ids: OrderedDict[str, None] = OrderedDict()
        self._capacity = capacity

    def __contains__(self, event_id: str) -> bool:
        if event_id in self._ids:
            self._ids.move_to_end(event_id)
            return True
        return False

    def add(self, event_id: str) -> None:
        self._ids[event_id] = None
        self._ids.move_to_end(event_id)
        while len(self._ids) > self._capacity:
            self._ids.popitem(last=False)

    def __len__(self) -> int:
        return len(self._ids)


@dataclass(frozen=True)
class Outgoing:
    topic: str
    key: str
    value: dict

    def headers(self) -> list[tuple[str, bytes]]:
        # the README's tooling headers; the body stays the source of truth
        return [(name, str(self.value[name]).encode()) for name in ("event_id", "event_type", "correlation_id")]

    def encoded(self) -> bytes:
        return json.dumps(self.value, ensure_ascii=False).encode("utf-8")


def _now() -> str:
    # UTC with milliseconds and a Z, the envelope's occurred_at pattern
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def envelope(event_type: str, user_id: str, correlation_id: Any, payload: dict) -> dict:
    correlation = str(correlation_id) if correlation_id and _CORRELATION.match(str(correlation_id)) else str(uuid.uuid4())
    return {"event_id": str(uuid.uuid4()), "event_type": event_type, "occurred_at": _now(), "user_id": user_id,
            "correlation_id": correlation, "payload": payload}


def _failed(event: dict, result_version: int, reason: str) -> Outgoing:
    payload = {"iqEventId": event["event_id"], "resultVersion": result_version, "reason": reason}
    return Outgoing(FAILED, event["user_id"], envelope(FAILED, event["user_id"], event.get("correlation_id"), payload))


def insight_for(event: Any, llm: ChatModel | None) -> Outgoing | None:
    """The answer to one calculated event; None when the event cannot even be answered (no id, user or result
    version to put in a reply): it is logged and skipped."""
    if not isinstance(event, dict):
        log.error("skipped a %s message that is not a JSON object", CALCULATED)
        return None
    event_id, user_id = event.get("event_id"), event.get("user_id")
    payload = event.get("payload") if isinstance(event.get("payload"), dict) else {}
    result_version = payload.get("resultVersion")
    if not isinstance(event_id, str) or not isinstance(user_id, str) or not user_id \
            or not isinstance(result_version, int) or isinstance(result_version, bool) or result_version < 0:
        log.error("skipped a %s message without event_id, user_id or resultVersion", CALCULATED)
        return None

    if event.get("event_type") != CALCULATED:
        return _failed(event, result_version, "INVALID_EVENT")
    try:
        request = ExplainRequest.model_validate({key: payload.get(key) for key in ("score", "segment", "factorBreakdown")})
    except ValidationError as error:
        log.warning("event %s has an unreadable IQ result: %s", event_id, error.errors()[:1])
        return _failed(event, result_version, "INVALID_EVENT")

    try:
        response = explain(request, llm)
    except Exception:    # explain() falls back on every model error; anything else is a bug, not the user's problem
        log.exception("explaining event %s failed", event_id)
        return _failed(event, result_version, "INTERNAL_ERROR")

    insight = {"iqEventId": event_id, "resultVersion": result_version, "explanation": response.explanation,
               "model": response.model or "template", "numbersVerified": response.numbers_verified,
               "fallbackUsed": response.fallback_used, "fallbackReason": response.fallback_reason}
    return Outgoing(GENERATED, user_id, envelope(GENERATED, user_id, event.get("correlation_id"), insight))


class Producer(Protocol):
    async def send_and_wait(self, topic: str, value: bytes, key: bytes, headers: list) -> Any: ...


class InsightWorker:
    """Turns calculated events into insights; the Kafka wiring (messaging/kafka.py) and the tests feed it messages."""

    def __init__(self, producer: Producer, llm_factory: Callable[[], ChatModel | None],
                 processed: ProcessedEvents | None = None, retry_seconds: float = 1.0, max_retry_seconds: float = 30.0):
        self._producer = producer
        self._llm_factory = llm_factory
        self.processed = processed or ProcessedEvents()
        self._retry = retry_seconds
        self._max_retry = max_retry_seconds

    @staticmethod
    def decode(raw: bytes | str | dict | None) -> Any:
        if isinstance(raw, (bytes, bytearray)):
            raw = raw.decode("utf-8", errors="replace")
        if isinstance(raw, str):
            try:
                return json.loads(raw)
            except ValueError:
                return None
        return raw

    async def handle(self, raw: bytes | str | dict | None, headers: Any = None) -> Outgoing | None:
        """Explains one message and publishes the insight; a duplicate (same event_id) is skipped. headers = the
        Kafka message headers: a ``traceparent`` there makes this span a child of the producer's."""
        event = self.decode(raw)
        event_id = event.get("event_id") if isinstance(event, dict) else None
        correlation_id = event.get("correlation_id") if isinstance(event, dict) else None
        with _tracer.start_as_current_span(
                f"{CALCULATED} process", context=propagate.extract(_carrier(headers)), kind=SpanKind.CONSUMER,
                attributes=_span_attributes(CALCULATED, "process", event_id, correlation_id)) as span:
            if isinstance(event_id, str) and event_id in self.processed:
                log.info("skipped duplicate event %s", event_id)
                span.set_attribute("ainvest.duplicate", True)
                return None
            # the model call is blocking (httpx) and can take a minute: off the event loop (to_thread copies the
            # context, so the Ollama call is a child span of this one)
            outgoing = await asyncio.to_thread(insight_for, event, self._llm_factory())
            if outgoing is not None:
                span.set_attribute("ainvest.insight", outgoing.topic)
                if outgoing.topic == FAILED:
                    span.set_status(Status(StatusCode.ERROR, outgoing.value["payload"]["reason"]))
                await self._publish(outgoing)
                log.info("published %s for event %s", outgoing.topic, event_id)
            if isinstance(event_id, str):
                self.processed.add(event_id)
            return outgoing

    async def _publish(self, outgoing: Outgoing) -> None:
        """At-least-once: a publish that fails (Kafka down) is retried with a growing pause until it succeeds or the
        task is cancelled. The explanation is not computed again, and the offset is not committed meanwhile, so the
        partition waits instead of losing the event."""
        delay = self._retry
        while True:
            try:
                with _tracer.start_as_current_span(
                        f"{outgoing.topic} publish", kind=SpanKind.PRODUCER,
                        attributes=_span_attributes(outgoing.topic, "send", outgoing.value["event_id"],
                                                    outgoing.value["correlation_id"])):
                    # the trace goes on with the message: Financial IQ can continue it
                    trace_headers: dict[str, str] = {}
                    propagate.inject(trace_headers)
                    headers = outgoing.headers() + [(k, v.encode()) for k, v in trace_headers.items()]
                    await self._producer.send_and_wait(outgoing.topic, value=outgoing.encoded(),
                                                       key=outgoing.key.encode("utf-8"), headers=headers)
                return
            except asyncio.CancelledError:
                raise
            except Exception as error:   # noqa: BLE001 - any publish error is retried the same way
                log.warning("publishing %s failed (%s), retrying in %.0f s", outgoing.topic, error, delay)
                await asyncio.sleep(delay)
                delay = min(max(delay, 0.1) * 2, self._max_retry)

    async def run(self, consumer) -> None:
        """Consumes until cancelled; commits after each message is answered."""
        async for message in consumer:
            await self.handle(message.value, getattr(message, "headers", None))
            await consumer.commit()
