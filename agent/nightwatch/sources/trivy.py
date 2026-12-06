"""Trivy Operator VulnerabilityReports: known holes in running images."""

from nightwatch.models import Alert, Severity, Source


def from_trivy(payload: dict, *, tenant_id: str, cluster: str) -> Alert | None:
    meta = payload.get("metadata") or {}
    report = payload.get("report") or {}
    summary = report.get("summary") or {}
    critical = int(summary.get("criticalCount", 0))
    high = int(summary.get("highCount", 0))
    if critical == 0 and high == 0:
        return None
    labels = meta.get("labels") or {}
    artifact = report.get("artifact") or {}
    image = artifact.get("repository")
    if image and artifact.get("tag"):
        image = f"{image}:{artifact['tag']}"
    severity = Severity.CRITICAL if critical else Severity.HIGH
    workload = labels.get("trivy-operator.resource.name")
    return Alert(
        tenant_id=tenant_id,
        cluster=cluster,
        source=Source.TRIVY,
        rule="Vulnerable image running",
        severity=severity,
        message=f"{image}: {critical} critical, {high} high vulnerabilities",
        namespace=meta.get("namespace"),
        image=image,
        raw={
            "summary": summary,
            "workload": workload,
            "kind": labels.get("trivy-operator.resource.kind"),
        },
    )
