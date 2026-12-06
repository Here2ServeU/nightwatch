"""Kubernetes audit events: who did what, and was it risky?"""

from nightwatch.models import Alert, Severity, Source

RISKY_RESOURCES = {"clusterrolebindings", "rolebindings", "clusterroles", "secrets"}
RISKY_VERBS = {"create", "update", "patch", "delete", "escalate", "bind", "impersonate"}
SYSTEM_PREFIXES = ("system:serviceaccount:kube-system:", "system:kube-", "system:node:")


def from_audit(payload: dict, *, tenant_id: str, cluster: str) -> Alert | None:
    verb = str(payload.get("verb", "")).lower()
    ref = payload.get("objectRef") or {}
    resource = str(ref.get("resource", "")).lower()
    user = (payload.get("user") or {}).get("username", "")

    if user.startswith(SYSTEM_PREFIXES):
        return None

    is_exec = resource == "pods" and ref.get("subresource") in {"exec", "attach"}
    is_rbac_change = resource in RISKY_RESOURCES and verb in RISKY_VERBS
    if not (is_exec or is_rbac_change):
        return None

    if is_exec:
        rule, severity = "Interactive exec into pod", Severity.MEDIUM
    elif resource in {"clusterrolebindings", "clusterroles"}:
        rule, severity = "Cluster-wide RBAC change", Severity.HIGH
    elif resource == "secrets":
        rule, severity = f"Secret {verb}", Severity.MEDIUM
    else:
        rule, severity = "Namespace RBAC change", Severity.MEDIUM

    name = ref.get("name", "")
    return Alert(
        tenant_id=tenant_id,
        cluster=cluster,
        source=Source.AUDIT,
        rule=rule,
        severity=severity,
        message=f"{user} {verb} {resource}/{name}".strip(),
        namespace=ref.get("namespace"),
        pod=name if resource == "pods" else None,
        user=user,
        raw=payload,
    )
