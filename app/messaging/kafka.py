import asyncio
import json
import logging
from aiokafka import AIOKafkaConsumer, AIOKafkaProducer
from app.core.config import settings

log = logging.getLogger("kafka")

_producer: AIOKafkaProducer | None = None
_consumer: AIOKafkaConsumer | None = None
_task: asyncio.Task | None = None

async def start_kafka(on_message):
    global _producer, _consumer, _task
    _producer = AIOKafkaProducer(bootstrap_servers=settings.kafka_bootstrap_servers)
    await _producer.start()

    _consumer = AIOKafkaConsumer(
        "demo-bank.ledger.events",
        "demo-bank.payments.events",
        bootstrap_servers=settings.kafka_bootstrap_servers,
        group_id=settings.kafka_group_id,
        enable_auto_commit=True,
        auto_offset_reset="earliest",
    )
    await _consumer.start()

    async def loop():
        assert _consumer is not None
        try:
            async for msg in _consumer:
                try:
                    raw = msg.value.decode("utf-8")
                    payload = json.loads(raw)
                except Exception:
                    continue
                await on_message(msg.topic, payload)
        finally:
            log.warning("kafka.loop.stopped")

    _task = asyncio.create_task(loop())
    log.info("kafka.started")

async def stop_kafka():
    global _producer, _consumer, _task
    if _task:
        _task.cancel()
    if _consumer:
        await _consumer.stop()
    if _producer:
        await _producer.stop()

async def publish(topic: str, key: str, payload: dict):
    assert _producer is not None
    await _producer.send_and_wait(topic, key=key.encode("utf-8"), value=json.dumps(payload).encode("utf-8"))
