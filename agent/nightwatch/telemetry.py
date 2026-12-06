"""The night-watch log: metrics for the SLO, traces for every request."""

import time
from collections.abc import Iterator
from contextlib import contextmanager

from prometheus_client import Counter, Histogram

ALERTS = Counter("nightwatch_alerts_total", "Alerts received", ["source"])
ACTIONS = Counter("nightwatch_actions_total", "Actions requested", ["action", "tier"])
INJECTIONS = Counter("nightwatch_injections_total", "Alerts carrying injected instructions")
TRIAGE_SECONDS = Histogram(
    "nightwatch_triage_seconds",
    "Seconds from alert received to decision",
    buckets=(0.5, 1, 2, 5, 10, 20, 30, 60, 120),
)

_HISTOGRAMS = {"nightwatch_triage_seconds": TRIAGE_SECONDS}


@contextmanager
def timer(name: str) -> Iterator[None]:
    start = time.perf_counter()
    try:
        yield
    finally:
        _HISTOGRAMS[name].observe(time.perf_counter() - start)


def setup_tracing(app, endpoint: str | None, service: str = "nightwatch-agent") -> None:  # type: ignore[no-untyped-def]
    if not endpoint:
        return
    from opentelemetry import trace
    from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
    from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
    from opentelemetry.sdk.resources import Resource
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor

    provider = TracerProvider(resource=Resource.create({"service.name": service}))
    provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(endpoint=endpoint)))
    trace.set_tracer_provider(provider)
    FastAPIInstrumentor.instrument_app(app)
