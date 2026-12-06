"""The guards' rulebook. Pure functions, no cluster calls, fully tested.

The responder re-checks everything the agent claims. It trusts nothing.
"""

from dataclasses import dataclass
from datetime import UTC, datetime

AUTO = {"quarantine_pod"}
ASK = {"delete_pod", "scale_to_zero", "cordon_node", "revoke_sa_tokens", "recommend_rollback"}
ALLOWED = AUTO | ASK
PROTECTED_NAMESPACES = {"kube-system", "kube-public", "kube-node-lease", "nightwatch"}


@dataclass(frozen=True)
class Verdict:
    decision: str  # execute | wait | expired | denied | refused
    reason: str


def decide(spec: dict, now: datetime | None = None) -> Verdict:
    now = now or datetime.now(UTC)
    action = spec.get("action", "")
    if action not in ALLOWED:
        return Verdict("refused", f"action {action!r} is not on the allowlist")

    namespace = spec.get("targetNamespace")
    if action != "cordon_node" and (not namespace or namespace in PROTECTED_NAMESPACES):
        return Verdict("refused", f"namespace {namespace!r} is protected or missing")
    if not spec.get("target"):
        return Verdict("refused", "no target")

    if spec.get("denied"):
        return Verdict("denied", f"denied by {spec.get('approvedBy', 'a human')}")

    # The tier comes from OUR list, not from the request.
    needs_human = action in ASK
    if needs_human and not spec.get("approved"):
        expires = _parse(spec.get("expiresAt"))
        if expires is None or now >= expires:
            return Verdict("expired", "no answer before the timeout means no")
        return Verdict("wait", "waiting for a human yes")

    if not needs_human and not spec.get("approved"):
        return Verdict("wait", "auto action not yet released by the agent")

    return Verdict("execute", "allowed")


def _parse(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=UTC)


QUARANTINE_LABEL = "nightwatch.io/quarantine"


def quarantine_policy(namespace: str) -> dict:
    """Deny all traffic in and out of any pod carrying the quarantine label."""
    return {
        "apiVersion": "networking.k8s.io/v1",
        "kind": "NetworkPolicy",
        "metadata": {
            "name": "nightwatch-quarantine",
            "namespace": namespace,
            "labels": {"app.kubernetes.io/managed-by": "nightwatch"},
        },
        "spec": {
            "podSelector": {"matchLabels": {QUARANTINE_LABEL: "true"}},
            "policyTypes": ["Ingress", "Egress"],
            "ingress": [],
            "egress": [],
        },
    }
