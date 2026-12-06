"""Watchtowers: turn each tool's raw alarm into one normalized Alert."""

from nightwatch.models import Alert, Source
from nightwatch.sources.audit import from_audit
from nightwatch.sources.falco import from_falco
from nightwatch.sources.kyverno import from_kyverno
from nightwatch.sources.trivy import from_trivy

PARSERS = {
    Source.FALCO: from_falco,
    Source.AUDIT: from_audit,
    Source.TRIVY: from_trivy,
    Source.KYVERNO: from_kyverno,
}


def normalize(source: Source, payload: dict, tenant_id: str, cluster: str) -> Alert | None:
    """Return an Alert, or None when the payload is not worth an incident."""
    parser = PARSERS[source]
    return parser(payload, tenant_id=tenant_id, cluster=cluster)


def source_for_subject(subject: str) -> Source:
    """alerts.falco -> Source.FALCO"""
    return Source(subject.rsplit(".", 1)[-1])
