"""One alarm's journey through the castle:

watchtower -> ledger -> captain's eyes -> injection guard -> library
-> captain's judgment -> (auto: guards' hands | ask: the bell) -> ledger
"""

import logging
from dataclasses import dataclass, field

from nightwatch import telemetry
from nightwatch.actions import ActionName, ActionRequest, Tier, is_target_allowed, tier_for
from nightwatch.approvals import SlackBell
from nightwatch.dispatch import ActionSink
from nightwatch.enrich import ClusterReader, enrich
from nightwatch.gateway import Gateway
from nightwatch.guard import scan_alert_fields
from nightwatch.models import Alert, Incident, IncidentStatus
from nightwatch.store import Store
from nightwatch.triage import triage_alert

log = logging.getLogger(__name__)


@dataclass
class Castle:
    """Everything the pipeline needs. Parts left as None are simply skipped."""

    store: Store
    reader: ClusterReader | None = None
    gateway: Gateway | None = None
    library: object | None = None  # KeywordLibrary or VectorLibrary
    sink: ActionSink | None = None
    bell: SlackBell | None = None
    daily_token_budget: int = 200_000
    dry_run: bool = True
    auto_actions_enabled: bool = True
    approval_timeout_seconds: int = 900
    pending: dict[str, str] = field(default_factory=dict)  # resource -> incident id


def target_for(action: ActionName, incident: Incident) -> str | None:
    alert, enr = incident.alert, incident.enrichment
    if action in {ActionName.QUARANTINE_POD, ActionName.DELETE_POD}:
        return alert.pod
    if action == ActionName.SCALE_TO_ZERO and enr and enr.owner_kind == "ReplicaSet":
        return enr.owner_name.rsplit("-", 1)[0] if enr.owner_name else None
    if action == ActionName.CORDON_NODE:
        return alert.node
    if action == ActionName.REVOKE_SA_TOKENS:
        return enr.service_account if enr else None
    if action == ActionName.RECOMMEND_ROLLBACK:
        workload = alert.raw.get("workload") if isinstance(alert.raw, dict) else None
        if workload:
            return str(workload)
        return enr.owner_name if enr and enr.owner_name else alert.pod
    return None


async def _search_library(castle: Castle, query: str) -> list[str]:
    if castle.library is None:
        return []
    result = castle.library.search(query)  # type: ignore[attr-defined]
    if hasattr(result, "__await__"):
        result = await result
    return list(result)


async def process(alert: Alert, castle: Castle) -> Incident:
    with telemetry.timer("nightwatch_triage_seconds"):
        incident = Incident(tenant_id=alert.tenant_id, cluster=alert.cluster, alert=alert)
        await castle.store.save_incident(incident)
        await castle.store.audit(
            alert.tenant_id,
            "agent",
            "alert_received",
            {"rule": alert.rule, "source": alert.source},
            incident.id,
        )
        await castle.store.record_usage(alert.tenant_id, "alert", 1)
        telemetry.ALERTS.labels(source=alert.source.value).inc()

        # The captain's eyes (read-only)
        incident.enrichment = enrich(alert, castle.reader)

        # Injection guard: attacker-written text is data, never orders
        hits = scan_alert_fields(
            alert.message,
            alert.pod,
            alert.image,
            alert.user,
            *(incident.enrichment.recent_events if incident.enrichment else []),
        )
        if hits:
            incident.injection_flagged = True
            telemetry.INJECTIONS.inc()
            await castle.store.audit(
                alert.tenant_id, "agent", "injection_flagged", {"phrases": hits[:5]}, incident.id
            )

        # The library and the captain's judgment
        hints = await _search_library(castle, f"{alert.rule} {alert.message}")
        used = await castle.store.tokens_used_today(alert.tenant_id)
        triage, tokens = await triage_alert(
            alert,
            incident.enrichment,
            gateway=castle.gateway,
            tokens_left=castle.daily_token_budget - used,
            runbook_hints=hints,
            injection_flagged=incident.injection_flagged,
        )
        incident.triage = triage
        if tokens:
            await castle.store.record_usage(alert.tenant_id, "tokens", tokens)
        await castle.store.record_usage(alert.tenant_id, "triage", 1)
        await castle.store.audit(
            alert.tenant_id, "agent", "triaged", triage.model_dump(), incident.id
        )

        await _decide(incident, castle)
        await castle.store.save_incident(incident)
        return incident


async def _decide(incident: Incident, castle: Castle) -> None:
    assert incident.triage is not None
    action = ActionName(incident.triage.proposed_action)
    tier = tier_for(action)

    if action in {ActionName.NONE, ActionName.NOTIFY}:
        if castle.bell and action == ActionName.NOTIFY:
            await castle.bell.notify(f"NightWatch: {incident.triage.summary}")
        return

    target = target_for(action, incident)
    namespace_ok = action == ActionName.CORDON_NODE or is_target_allowed(incident.alert.namespace)
    if castle.sink is None or not target or not namespace_ok:
        await castle.store.audit(
            incident.tenant_id,
            "agent",
            "action_skipped",
            {"action": action, "reason": "no target or protected namespace"},
            incident.id,
        )
        return

    auto = tier == Tier.AUTO and castle.auto_actions_enabled
    request = ActionRequest(
        incident_id=incident.id,
        tenant_id=incident.tenant_id,
        action=action,
        namespace=incident.alert.namespace,
        target=target,
        reason=incident.triage.summary,
        tier=tier,
        approved=auto,
        dry_run=castle.dry_run,
    )
    resource = castle.sink.submit(request, castle.approval_timeout_seconds)
    telemetry.ACTIONS.labels(action=action.value, tier=tier.value).inc()
    await castle.store.audit(
        incident.tenant_id,
        "agent",
        "action_requested",
        {"resource": resource, **request.model_dump()},
        incident.id,
    )

    if auto:
        incident.status = IncidentStatus.CONTAINED
        if castle.bell:
            await castle.bell.notify(
                f"NightWatch {'(dry run) ' if castle.dry_run else ''}took action "
                f"`{action.value}` on `{incident.alert.namespace}/{target}`: "
                f"{incident.triage.summary}"
            )
    else:
        incident.status = IncidentStatus.WAITING_APPROVAL
        castle.pending[resource] = incident.id
        if castle.bell:
            await castle.bell.ring(incident, action.value, resource)
