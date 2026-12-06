"""Kyverno PolicyReport results: rules the castle agreed on, and who broke them."""

from nightwatch.models import Alert, Severity, Source

KYVERNO_SEVERITY = {
    "critical": Severity.CRITICAL,
    "high": Severity.HIGH,
    "medium": Severity.MEDIUM,
    "low": Severity.LOW,
    "info": Severity.INFO,
}


def from_kyverno(payload: dict, *, tenant_id: str, cluster: str) -> Alert | None:
    """Payload = one failed result from a PolicyReport."""
    if str(payload.get("result", "")).lower() not in {"fail", "error"}:
        return None
    severity = KYVERNO_SEVERITY.get(str(payload.get("severity", "medium")).lower(), Severity.MEDIUM)
    resources = payload.get("resources") or [{}]
    first = resources[0]
    kind = str(first.get("kind", ""))
    return Alert(
        tenant_id=tenant_id,
        cluster=cluster,
        source=Source.KYVERNO,
        rule=f"{payload.get('policy', 'policy')}/{payload.get('rule', 'rule')}",
        severity=severity,
        message=str(payload.get("message", ""))[:1000],
        namespace=first.get("namespace"),
        pod=first.get("name") if kind == "Pod" else None,
        raw=payload,
    )
