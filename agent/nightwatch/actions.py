"""The ONLY actions NightWatch can ever take, and who decides.

The AI can name one of these. It cannot invent a new one, add flags, or run
a command. The responder enforces the same list on its side (defense in depth).
"""

from enum import StrEnum

from pydantic import BaseModel


class Tier(StrEnum):
    AUTO = "auto"  # the watch closes a gate, then tells you
    ASK = "ask"  # ring the bell; a human must say yes
    NEVER = "never"  # not the watch's job


class ActionName(StrEnum):
    NONE = "none"
    NOTIFY = "notify"
    QUARANTINE_POD = "quarantine_pod"
    DELETE_POD = "delete_pod"
    SCALE_TO_ZERO = "scale_to_zero"
    CORDON_NODE = "cordon_node"
    REVOKE_SA_TOKENS = "revoke_sa_tokens"
    RECOMMEND_ROLLBACK = "recommend_rollback"


TIERS: dict[ActionName, Tier] = {
    ActionName.NONE: Tier.AUTO,
    ActionName.NOTIFY: Tier.AUTO,
    ActionName.QUARANTINE_POD: Tier.AUTO,
    ActionName.DELETE_POD: Tier.ASK,
    ActionName.SCALE_TO_ZERO: Tier.ASK,
    ActionName.CORDON_NODE: Tier.ASK,
    ActionName.REVOKE_SA_TOKENS: Tier.ASK,
    ActionName.RECOMMEND_ROLLBACK: Tier.ASK,
}

# Words the AI might produce that must always be refused.
NEVER_ACTIONS = {
    "delete_namespace",
    "delete_pvc",
    "delete_volume",
    "change_iam",
    "disable_logging",
    "disable_nightwatch",
    "exec",
    "run_command",
}

# Namespaces the responder never touches, whatever the AI says.
PROTECTED_NAMESPACES = {"kube-system", "kube-public", "kube-node-lease", "nightwatch"}


class ActionRequest(BaseModel):
    """What the captain hands to the guards. Becomes a NightWatchAction resource."""

    incident_id: str
    tenant_id: str
    action: ActionName
    namespace: str | None = None
    target: str | None = None  # pod, deployment, node or service account name
    reason: str
    tier: Tier
    approved: bool = False
    dry_run: bool = True


def parse_action(name: str) -> ActionName | None:
    """Return a known action, or None. Never raises on model output."""
    cleaned = (name or "").strip().lower()
    if cleaned in NEVER_ACTIONS:
        return None
    try:
        return ActionName(cleaned)
    except ValueError:
        return None


def tier_for(action: ActionName) -> Tier:
    return TIERS.get(action, Tier.NEVER)


def is_target_allowed(namespace: str | None) -> bool:
    return namespace is not None and namespace not in PROTECTED_NAMESPACES
