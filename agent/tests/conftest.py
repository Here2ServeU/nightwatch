import pytest

from nightwatch.models import Alert, Severity, Source


def falco_shell_payload(pod: str = "web-7d9f8-abcde", ns: str = "shop") -> dict:
    return {
        "rule": "Terminal shell in container",
        "priority": "Notice",
        "hostname": "worker-1",
        "output": f"A shell was spawned in a container (user=root pod={pod} ns={ns} shell=bash)",
        "output_fields": {
            "k8s.ns.name": ns,
            "k8s.pod.name": pod,
            "container.name": "web",
            "container.image.repository": "registry.example.com/shop/web",
            "container.image.tag": "1.4.2",
            "user.name": "root",
        },
    }


def falco_miner_payload() -> dict:
    return {
        "rule": "Detect outbound connections to common miner pool ports",
        "priority": "Critical",
        "hostname": "worker-2",
        "output": (
            "Outbound connection to stratum+tcp://pool.example:3333 (proc=xmrig pod=cpu-burner)"
        ),
        "output_fields": {
            "k8s.ns.name": "playground",
            "k8s.pod.name": "cpu-burner",
            "container.name": "miner",
            "container.image.repository": "docker.io/library/busybox",
            "container.image.tag": "1.36",
        },
    }


class FakeReader:
    def __init__(self, privileged: bool = False) -> None:
        self.privileged = privileged

    def read_pod(self, namespace: str, name: str) -> dict:
        return {
            "metadata": {
                "labels": {"app": "web"},
                "owner_references": [{"kind": "ReplicaSet", "name": "web-7d9f8"}],
            },
            "spec": {
                "service_account_name": "web",
                "containers": [
                    {
                        "image": "registry.example.com/shop/web:1.4.2",
                        "security_context": {"privileged": self.privileged},
                    }
                ],
            },
        }

    def pod_events(self, namespace: str, name: str) -> list[str]:
        return ["Started: Started container web"]


@pytest.fixture
def shell_alert() -> Alert:
    return Alert(
        tenant_id="t1",
        cluster="c1",
        source=Source.FALCO,
        rule="Terminal shell in container",
        severity=Severity.LOW,
        message="A shell was spawned",
        namespace="shop",
        pod="web-7d9f8-abcde",
        node="worker-1",
    )
