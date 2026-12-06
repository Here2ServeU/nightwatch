"""Rule-based triage: the night watch still works when the AI budget is spent
or the model is down. Simple, predictable, and always available."""

from nightwatch.actions import ActionName
from nightwatch.models import Alert, Enrichment, Severity, Source, Triage

MINER_HINTS = ("xmrig", "minerd", "cryptonight", "stratum+tcp", "coinhive", "miner")
SHELL_RULES = ("shell in container", "interactive exec into pod")


def rule_triage(alert: Alert, enrichment: Enrichment | None) -> Triage:
    text = f"{alert.rule} {alert.message} {alert.image or ''}".lower()

    if any(h in text for h in MINER_HINTS):
        return Triage(
            summary="A container looks like it is mining cryptocurrency.",
            severity=Severity.CRITICAL,
            confidence=0.8,
            likely_cause="A compromised or malicious image is running a miner.",
            blast_radius=f"Pod {alert.pod} in {alert.namespace}; it burns CPU and money.",
            proposed_action=ActionName.QUARANTINE_POD,
            reasoning="Known miner names or pool addresses appear in the alert.",
            decided_by="rules",
        )

    if any(r in alert.rule.lower() for r in SHELL_RULES):
        risky = bool(enrichment and (enrichment.privileged or enrichment.host_network))
        return Triage(
            summary="Someone opened an interactive shell inside a running container.",
            severity=Severity.HIGH if risky else Severity.MEDIUM,
            confidence=0.6,
            likely_cause="Hands-on debugging, or an attacker exploring after a break-in.",
            blast_radius=f"Pod {alert.pod} in {alert.namespace}"
            + (" (privileged, can reach the node)" if risky else ""),
            proposed_action=ActionName.QUARANTINE_POD if risky else ActionName.NOTIFY,
            reasoning="Shells in production containers are rare; privilege raises the risk.",
            decided_by="rules",
        )

    if alert.source == Source.AUDIT and "rbac" in alert.rule.lower():
        return Triage(
            summary=f"{alert.user} changed who is allowed to do what in the cluster.",
            severity=alert.severity,
            confidence=0.5,
            likely_cause="An admin change, or someone giving themselves more power.",
            blast_radius="Depends on the role granted; cluster-wide roles reach everything.",
            proposed_action=ActionName.NOTIFY,
            reasoning="Permission changes need a human to confirm they were planned.",
            decided_by="rules",
        )

    if alert.source == Source.TRIVY:
        return Triage(
            summary=f"A running image has known serious vulnerabilities: {alert.image}.",
            severity=alert.severity,
            confidence=0.9,
            likely_cause="An outdated base image or library.",
            blast_radius=f"Every workload using {alert.image}.",
            proposed_action=ActionName.RECOMMEND_ROLLBACK
            if alert.severity == Severity.CRITICAL
            else ActionName.NOTIFY,
            reasoning="Patch or roll back to a fixed image; this is not an active attack.",
            decided_by="rules",
        )

    return Triage(
        summary=f"{alert.rule} in {alert.namespace or 'the cluster'}.",
        severity=alert.severity,
        confidence=0.4,
        likely_cause="Not enough information to say yet.",
        blast_radius=f"Pod {alert.pod}" if alert.pod else "Unknown",
        proposed_action=ActionName.NOTIFY,
        reasoning="No specific rule matched; a human should look.",
        decided_by="rules",
    )
