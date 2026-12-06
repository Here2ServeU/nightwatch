"""Falco (through Falcosidekick) runtime alerts: shells, miners, odd syscalls."""

from nightwatch.models import Alert, Severity, Source

PRIORITY_TO_SEVERITY = {
    "emergency": Severity.CRITICAL,
    "alert": Severity.CRITICAL,
    "critical": Severity.CRITICAL,
    "error": Severity.HIGH,
    "warning": Severity.MEDIUM,
    "notice": Severity.LOW,
    "informational": Severity.INFO,
    "debug": Severity.INFO,
}


def from_falco(payload: dict, *, tenant_id: str, cluster: str) -> Alert | None:
    fields = payload.get("output_fields") or {}
    priority = str(payload.get("priority", "notice")).lower()
    severity = PRIORITY_TO_SEVERITY.get(priority, Severity.LOW)
    if severity == Severity.INFO:
        return None
    image_repo = fields.get("container.image.repository")
    image_tag = fields.get("container.image.tag")
    image = f"{image_repo}:{image_tag}" if image_repo and image_tag else image_repo
    return Alert(
        tenant_id=tenant_id,
        cluster=cluster,
        source=Source.FALCO,
        rule=str(payload.get("rule", "unknown")),
        severity=severity,
        message=str(payload.get("output", ""))[:2000],
        namespace=fields.get("k8s.ns.name"),
        pod=fields.get("k8s.pod.name"),
        container=fields.get("container.name"),
        node=payload.get("hostname"),
        image=image,
        user=fields.get("user.name"),
        raw=payload,
    )
