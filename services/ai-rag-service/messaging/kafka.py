"""Kafka wiring of the insight worker (aiokafka). Started by the FastAPI lifespan only when KAFKA_ENABLED=true.

The HTTP API never waits for Kafka: the connection is made in a background task that retries every few seconds, so a
broker that is down (or not started yet in compose) only delays the insights, it does not stop the service.
"""

import asyncio
import logging

from api.deps import get_chat_model
from core.config import Settings
from messaging.insights import CALCULATED, InsightWorker, ProcessedEvents

log = logging.getLogger("ai.kafka")
_RECONNECT_SECONDS = 5.0


class KafkaInsightService:
    def __init__(self, settings: Settings):
        self._settings = settings
        self._task: asyncio.Task | None = None
        # kept across reconnects: a rebalance after a broker hiccup redelivers what was not committed
        self._processed = ProcessedEvents()

    def start(self) -> None:
        self._task = asyncio.create_task(self._run_forever(), name="kafka-insights")

    async def stop(self) -> None:
        if self._task is None:
            return
        self._task.cancel()
        try:
            await self._task
        except asyncio.CancelledError:
            pass

    async def _run_forever(self) -> None:
        while True:
            try:
                await self._run_once()
            except asyncio.CancelledError:
                raise
            except Exception as error:   # noqa: BLE001 - broker down, rebalance error...: reconnect
                log.warning("kafka insight worker stopped (%s), reconnecting in %.0f s", error, _RECONNECT_SECONDS)
                await asyncio.sleep(_RECONNECT_SECONDS)

    async def _run_once(self) -> None:
        # imported here so the service runs without aiokafka installed while Kafka is off
        from aiokafka import AIOKafkaConsumer, AIOKafkaProducer

        servers = self._settings.kafka_bootstrap_servers
        producer = AIOKafkaProducer(bootstrap_servers=servers, acks="all", enable_idempotence=True)
        consumer = AIOKafkaConsumer(CALCULATED, bootstrap_servers=servers, group_id=self._settings.kafka_group_id,
                                    enable_auto_commit=False, auto_offset_reset="earliest")
        await producer.start()
        try:
            await consumer.start()
            try:
                log.info("kafka insight worker consuming %s from %s", CALCULATED, servers)
                await InsightWorker(producer, get_chat_model, self._processed).run(consumer)
            finally:
                await consumer.stop()
        finally:
            await producer.stop()
