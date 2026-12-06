from conftest import falco_miner_payload, falco_shell_payload

from nightwatch.models import Severity, Source
from nightwatch.sources import normalize, source_for_subject


def test_falco_shell_becomes_alert():
    alert = normalize(Source.FALCO, falco_shell_payload(), tenant_id="t1", cluster="c1")
    assert alert is not None
    assert alert.pod == "web-7d9f8-abcde"
    assert alert.namespace == "shop"
    assert alert.image == "registry.example.com/shop/web:1.4.2"
    assert alert.severity == Severity.LOW


def test_falco_miner_is_critical():
    alert = normalize(Source.FALCO, falco_miner_payload(), tenant_id="t1", cluster="c1")
    assert alert is not None and alert.severity == Severity.CRITICAL


def test_falco_debug_is_ignored():
    payload = {**falco_shell_payload(), "priority": "Debug"}
    assert normalize(Source.FALCO, payload, tenant_id="t1", cluster="c1") is None


def test_audit_exec_is_flagged():
    event = {
        "verb": "create",
        "user": {"username": "alice@example.com"},
        "objectRef": {
            "resource": "pods",
            "subresource": "exec",
            "namespace": "shop",
            "name": "web-1",
        },
    }
    alert = normalize(Source.AUDIT, event, tenant_id="t1", cluster="c1")
    assert alert is not None and alert.rule == "Interactive exec into pod"


def test_audit_clusterrolebinding_is_high():
    event = {
        "verb": "create",
        "user": {"username": "mallory"},
        "objectRef": {"resource": "clusterrolebindings", "name": "give-me-admin"},
    }
    alert = normalize(Source.AUDIT, event, tenant_id="t1", cluster="c1")
    assert alert is not None and alert.severity == Severity.HIGH


def test_audit_system_users_are_ignored():
    event = {
        "verb": "update",
        "user": {"username": "system:kube-controller-manager"},
        "objectRef": {"resource": "secrets", "name": "x"},
    }
    assert normalize(Source.AUDIT, event, tenant_id="t1", cluster="c1") is None


def test_trivy_clean_report_is_ignored():
    report = {
        "metadata": {"namespace": "shop"},
        "report": {"summary": {"criticalCount": 0, "highCount": 0}},
    }
    assert normalize(Source.TRIVY, report, tenant_id="t1", cluster="c1") is None


def test_trivy_critical_report():
    report = {
        "metadata": {"namespace": "shop", "labels": {}},
        "report": {
            "summary": {"criticalCount": 2, "highCount": 5},
            "artifact": {"repository": "shop/web", "tag": "1.0"},
        },
    }
    alert = normalize(Source.TRIVY, report, tenant_id="t1", cluster="c1")
    assert alert is not None and alert.severity == Severity.CRITICAL
    assert "2 critical" in alert.message


def test_kyverno_fail_result():
    result = {
        "policy": "disallow-privileged",
        "rule": "privileged-containers",
        "result": "fail",
        "severity": "high",
        "message": "privileged not allowed",
        "resources": [{"kind": "Pod", "name": "bad", "namespace": "shop"}],
    }
    alert = normalize(Source.KYVERNO, result, tenant_id="t1", cluster="c1")
    assert alert is not None and alert.pod == "bad"


def test_subject_mapping():
    assert source_for_subject("alerts.kyverno") == Source.KYVERNO
