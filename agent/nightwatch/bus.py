"""The messenger road: read alerts from NATS JetStream, one at a time, durably.

If the agent restarts, unacknowledged alerts wait on the road. None are lost.
"""

import asyncio
import json
import logging

from nightwatch.config import Settings
from nightwatch.pipeline import Castle, process
from nightwatch.sources import normalize, source_for_subject

log = logging.getLogger(__name__)


async def run_consumer(settings: Settings, castle: Castle, stop: asyncio.Event) -> None:
    import nats
    from nats.js.api import ConsumerConfig, StreamConfig

    nc = await nats.connect(settings.nats_url, name="nightwatch-agent")
    js = nc.jetstream()
    await js.add_stream(
        StreamConfig(
            name=settings.nats_stream, subjects=settings.nats_subjects, max_age=7 * 24 * 3600
        )
    )
    sub = await js.pull_subscribe(
        "alerts.>", durable="nightwatch-agent", config=ConsumerConfig(ack_wait=120, max_deliver=5)
    )
    log.info("listening on the messenger road: %s", settings.nats_subjects)
    try:
        while not stop.is_set():
            try:
                msgs = await sub.fetch(10, timeout=5)
            except TimeoutError:
                continue
            for msg in msgs:
                await handle(msg, settings, castle)
    finally:
        await nc.drain()


async def handle(msg, settings: Settings, castle: Castle) -> None:  # type: ignore[no-untyped-def]
    try:
        payload = json.loads(msg.data)
        alert = normalize(
            source_for_subject(msg.subject),
            payload,
            tenant_id=settings.tenant_id,
            cluster=settings.cluster_name,
        )
        if alert is not None:
            await process(alert, castle)
        await msg.ack()
    except (json.JSONDecodeError, ValueError) as exc:
        log.warning("dropping unreadable alert on %s: %s", msg.subject, exc)
        await msg.term()
    except Exception:  # noqa: BLE001 - retry later instead of losing the alert
        log.exception("alert processing failed; it will be redelivered")
        await msg.nak(delay=10)
