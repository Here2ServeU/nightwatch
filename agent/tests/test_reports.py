from nightwatch.reports import ReportWatch


def test_trivy_reports_are_raised_once():
    watch = ReportWatch("t1", "c1")
    report = {
        "metadata": {"uid": "u1", "resourceVersion": "5", "namespace": "shop"},
        "report": {
            "summary": {"criticalCount": 1, "highCount": 0},
            "artifact": {"repository": "shop/web", "tag": "1"},
        },
    }
    assert len(watch.from_trivy_items([report])) == 1
    assert watch.from_trivy_items([report]) == []


def test_policy_report_results():
    watch = ReportWatch("t1", "c1")
    report = {
        "metadata": {"uid": "p1", "resourceVersion": "1"},
        "results": [
            {
                "policy": "require-limits",
                "rule": "limits",
                "result": "fail",
                "severity": "medium",
                "resources": [{"kind": "Pod", "name": "a", "namespace": "shop"}],
            },
            {"policy": "require-limits", "rule": "limits", "result": "pass"},
        ],
    }
    alerts = watch.from_policy_reports([report])
    assert [a.pod for a in alerts] == ["a"]
