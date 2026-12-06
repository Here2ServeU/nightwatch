from datetime import UTC, datetime, timedelta

from nightwatch_responder.policy import decide, quarantine_policy

NOW = datetime(2026, 12, 6, 12, 0, tzinfo=UTC)
LATER = (NOW + timedelta(minutes=15)).isoformat()
EARLIER = (NOW - timedelta(minutes=1)).isoformat()


def spec(**kw):
    base = {
        "action": "quarantine_pod",
        "targetNamespace": "shop",
        "target": "web-1",
        "approved": True,
        "expiresAt": LATER,
    }
    return {**base, **kw}


def test_auto_quarantine_executes():
    assert decide(spec(), NOW).decision == "execute"


def test_unknown_action_refused():
    assert decide(spec(action="delete_namespace"), NOW).decision == "refused"


def test_protected_namespace_refused():
    assert decide(spec(targetNamespace="kube-system"), NOW).decision == "refused"


def test_ask_action_waits_without_approval():
    assert decide(spec(action="delete_pod", approved=False), NOW).decision == "wait"


def test_silence_means_no():
    v = decide(spec(action="delete_pod", approved=False, expiresAt=EARLIER), NOW)
    assert v.decision == "expired"


def test_denied_is_final():
    assert decide(spec(action="delete_pod", denied=True), NOW).decision == "denied"


def test_request_cannot_downgrade_its_own_tier():
    # The agent marks tier=auto, but delete_pod is ASK on OUR list.
    v = decide(spec(action="delete_pod", tier="auto", approved=False), NOW)
    assert v.decision == "wait"


def test_cordon_needs_no_namespace():
    assert (
        decide(spec(action="cordon_node", targetNamespace=None, target="worker-1"), NOW).decision
        == "execute"
    )


def test_quarantine_policy_denies_everything():
    policy = quarantine_policy("shop")
    assert policy["spec"]["ingress"] == [] and policy["spec"]["egress"] == []
    assert policy["spec"]["policyTypes"] == ["Ingress", "Egress"]
