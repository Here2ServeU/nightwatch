"""NightWatch agent API: health, incidents, usage, Slack interactions, and alert intake."""

import asyncio
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from nightwatch import __version__, telemetry
from nightwatch.approvals import SlackBell, parse_interaction, verify_slack_signature
from nightwatch.config import Settings, get_settings
from nightwatch.models import Incident, Source
from nightwatch.pipeline import Castle, process
from nightwatch.runbooks import KeywordLibrary
from nightwatch.sources import normalize
from nightwatch.store import MemoryStore
from nightwatch.tenants import KeyRing, hash_key

logging.basicConfig(
    level=os.getenv("NIGHTWATCH_LOG_LEVEL", "INFO"),
    format='{"t":"%(asctime)s","lvl":"%(levelname)s","msg":"%(message)s"}',
)
log = logging.getLogger("nightwatch")

RUNBOOKS = Path(os.getenv("NIGHTWATCH_RUNBOOKS", "/app/runbooks"))


def build_castle(settings: Settings) -> Castle:
    from nightwatch.gateway import Gateway

    store = MemoryStore()
    gateway = None
    if settings.gateway_url and os.getenv("NIGHTWATCH_LLM_ENABLED", "true") == "true":
        gateway = Gateway(
            settings.gateway_url,
            settings.gateway_api_key.get_secret_value() if settings.gateway_api_key else None,
            settings.model_primary,
            settings.model_fallback,
            timeout=settings.llm_timeout_seconds,
        )
    bell = (
        SlackBell(settings.slack_bot_token.get_secret_value(), settings.slack_channel)
        if settings.slack_bot_token
        else None
    )
    return Castle(
        store=store,
        gateway=gateway,
        library=KeywordLibrary(RUNBOOKS),
        bell=bell,
        daily_token_budget=settings.daily_token_budget,
        dry_run=settings.dry_run,
        auto_actions_enabled=settings.auto_actions_enabled,
        approval_timeout_seconds=settings.approval_timeout_seconds,
    )


@asynccontextmanager
async def lifespan(app: FastAPI):  # type: ignore[no-untyped-def]
    settings = get_settings()
    castle = build_castle(settings)
    if settings.database_url:
        from nightwatch.store import PostgresStore

        pg = PostgresStore(settings.database_url.get_secret_value())
        await pg.open()
        castle.store = pg
    if os.getenv("NIGHTWATCH_IN_CLUSTER", "false") == "true":
        from nightwatch.dispatch import KubeActionSink
        from nightwatch.enrich import KubeReader

        castle.reader = KubeReader()
        castle.sink = KubeActionSink(settings.namespace)
    app.state.castle = castle
    app.state.ready = True
    stop = asyncio.Event()
    consumer = None
    if os.getenv("NIGHTWATCH_CONSUMER", "true") == "true":
        from nightwatch.bus import run_consumer

        consumer = asyncio.create_task(run_consumer(settings, castle, stop))
    poller = None
    if os.getenv("NIGHTWATCH_IN_CLUSTER", "false") == "true":
        from nightwatch.reports import ReportWatch, poll_reports

        async def handle(alert):  # type: ignore[no-untyped-def]
            await process(alert, castle)

        poller = asyncio.create_task(
            poll_reports(ReportWatch(settings.tenant_id, settings.cluster_name), handle, stop)
        )
    try:
        yield
    finally:
        app.state.ready = False
        stop.set()
        tasks = [t for t in (consumer, poller) if t]
        if tasks:
            await asyncio.wait(tasks, timeout=10)


app = FastAPI(title="NightWatch agent", version=__version__, lifespan=lifespan)
telemetry.setup_tracing(app, get_settings().otel_endpoint)


def castle_of(request: Request) -> Castle:
    return request.app.state.castle


def tenant_from_key(x_nightwatch_key: str | None = Header(default=None)) -> str:
    """API keys map to tenants. With no keys configured (laptop), the local tenant is used."""
    settings = get_settings()
    configured = os.getenv("NIGHTWATCH_API_KEY_HASHES", "")
    if not configured:
        return settings.tenant_id
    ring = KeyRing({h.split(":")[1]: h.split(":")[0] for h in configured.split(",") if ":" in h})
    tenant = ring.tenant_for(x_nightwatch_key)
    if tenant is None:
        raise HTTPException(status_code=401, detail="missing or unknown API key")
    return tenant


@app.get("/healthz")
async def healthz() -> dict:
    return {"status": "ok", "version": __version__}


@app.get("/readyz")
async def readyz(request: Request) -> Response:
    ready = getattr(request.app.state, "ready", False)
    return Response(status_code=200 if ready else 503)


@app.get("/metrics")
async def metrics() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/api/incidents")
async def list_incidents(
    request: Request, tenant: str = Depends(tenant_from_key)
) -> list[Incident]:
    return await castle_of(request).store.list_incidents(tenant)


@app.get("/api/incidents/{incident_id}")
async def get_incident(
    incident_id: str, request: Request, tenant: str = Depends(tenant_from_key)
) -> Incident:
    found = await castle_of(request).store.get_incident(tenant, incident_id)
    if not found:
        raise HTTPException(status_code=404, detail="incident not found")
    return found


@app.get("/api/usage")
async def usage(request: Request, tenant: str = Depends(tenant_from_key)) -> dict:
    return await castle_of(request).store.usage_summary(tenant)


@app.post("/api/ingest/{source}")
async def ingest(source: Source, request: Request, tenant: str = Depends(tenant_from_key)) -> dict:
    """Direct intake for webhooks (for example the API server's audit webhook)."""
    settings = get_settings()
    payload = await request.json()
    items: list = (
        list(payload["items"] or [])
        if isinstance(payload, dict) and "items" in payload
        else [payload]
    )
    ids = []
    for item in items:
        alert = normalize(source, item, tenant_id=tenant, cluster=settings.cluster_name)
        if alert is not None:
            incident = await process(alert, castle_of(request))
            ids.append(incident.id)
    return {"incidents": ids}


@app.post("/slack/interactions")
async def slack_interactions(request: Request) -> dict:
    settings = get_settings()
    if not settings.slack_signing_secret:
        raise HTTPException(status_code=404, detail="slack not configured")
    body = await request.body()
    ok = verify_slack_signature(
        settings.slack_signing_secret.get_secret_value(),
        request.headers.get("X-Slack-Request-Timestamp", ""),
        body,
        request.headers.get("X-Slack-Signature", ""),
    )
    if not ok:
        raise HTTPException(status_code=401, detail="bad signature")
    parsed = parse_interaction(body)
    if parsed is None:
        return {"text": "Nothing to do."}
    decision, resource, user = parsed
    castle = castle_of(request)
    if castle.sink is None:
        return {"text": "Responder not connected."}
    if decision == "approve":
        castle.sink.approve(resource, f"slack:{user}")
    else:
        castle.sink.deny(resource, f"slack:{user}")
    incident_id = castle.pending.pop(resource, None)
    await castle.store.audit(
        settings.tenant_id,
        f"human:slack:{user}",
        f"action_{decision}d",
        {"resource": resource},
        incident_id,
    )
    return {"text": f"Recorded: {decision} for {resource}."}


def key_hash_for(key: str) -> str:
    """Helper for operators: python -c 'from nightwatch.main import key_hash_for; ...'"""
    return hash_key(key)
