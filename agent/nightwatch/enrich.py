"""The captain's eyes: look around the pod, read-only.

The agent's ServiceAccount can only get/list/watch. It cannot change anything.
"""

import logging
from typing import Protocol

from nightwatch.models import Alert, Enrichment

log = logging.getLogger(__name__)


class ClusterReader(Protocol):
    def read_pod(self, namespace: str, name: str) -> dict | None: ...
    def pod_events(self, namespace: str, name: str) -> list[str]: ...


class KubeReader:
    """Read-only view of the cluster through the official client."""

    def __init__(self) -> None:
        from kubernetes import client, config

        try:
            config.load_incluster_config()
        except config.ConfigException:
            config.load_kube_config()
        self.core = client.CoreV1Api()

    def read_pod(self, namespace: str, name: str) -> dict | None:
        from kubernetes.client.exceptions import ApiException

        try:
            pod = self.core.read_namespaced_pod(name, namespace)
        except ApiException as exc:
            log.info("pod %s/%s not readable: %s", namespace, name, exc.status)
            return None
        return pod.to_dict()

    def pod_events(self, namespace: str, name: str) -> list[str]:
        events = self.core.list_namespaced_event(
            namespace, field_selector=f"involvedObject.name={name}", limit=10
        )
        return [f"{e.reason}: {e.message}" for e in events.items if e.message]


def enrich(alert: Alert, reader: ClusterReader | None) -> Enrichment:
    if reader is None or not alert.namespace or not alert.pod:
        return Enrichment(images=[alert.image] if alert.image else [])
    pod = reader.read_pod(alert.namespace, alert.pod)
    if not pod:
        return Enrichment(images=[alert.image] if alert.image else [])

    meta = pod.get("metadata") or {}
    spec = pod.get("spec") or {}
    owners = meta.get("owner_references") or []
    containers = spec.get("containers") or []
    privileged = any(
        ((c.get("security_context") or {}).get("privileged") is True) for c in containers
    )
    return Enrichment(
        owner_kind=owners[0].get("kind") if owners else None,
        owner_name=owners[0].get("name") if owners else None,
        service_account=spec.get("service_account_name"),
        images=[c.get("image", "") for c in containers],
        labels=meta.get("labels") or {},
        recent_events=reader.pod_events(alert.namespace, alert.pod),
        privileged=privileged,
        host_network=bool(spec.get("host_network")),
    )
