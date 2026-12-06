"""Hand an ActionRequest to the guards by creating a NightWatchAction resource.

The agent may only create and patch NightWatchAction objects in its own namespace.
It has no rights on pods, deployments, nodes or tokens. The responder does the work.
"""

from datetime import UTC, datetime, timedelta
from typing import Protocol

from nightwatch.actions import ActionRequest

GROUP, VERSION, PLURAL = "nightwatch.io", "v1alpha1", "nightwatchactions"


class ActionSink(Protocol):
    def submit(self, request: ActionRequest, expires_in_seconds: int) -> str: ...
    def approve(self, name: str, approver: str) -> None: ...
    def deny(self, name: str, approver: str) -> None: ...


def resource_name(request: ActionRequest) -> str:
    return f"nw-{request.incident_id[:8]}-{request.action.value.replace('_', '-')}"


def build_resource(request: ActionRequest, namespace: str, expires_in_seconds: int) -> dict:
    expires = datetime.now(UTC) + timedelta(seconds=expires_in_seconds)
    return {
        "apiVersion": f"{GROUP}/{VERSION}",
        "kind": "NightWatchAction",
        "metadata": {
            "name": resource_name(request),
            "namespace": namespace,
            "labels": {
                "nightwatch.io/tenant": request.tenant_id,
                "nightwatch.io/incident": request.incident_id[:63],
            },
        },
        "spec": {
            "incidentId": request.incident_id,
            "tenantId": request.tenant_id,
            "action": request.action.value,
            "tier": request.tier.value,
            "targetNamespace": request.namespace,
            "target": request.target,
            "reason": request.reason[:500],
            "approved": request.approved,
            "dryRun": request.dry_run,
            "expiresAt": expires.isoformat(),
        },
    }


class MemorySink:
    def __init__(self) -> None:
        self.items: dict[str, dict] = {}

    def submit(self, request: ActionRequest, expires_in_seconds: int) -> str:
        res = build_resource(request, "nightwatch", expires_in_seconds)
        self.items[res["metadata"]["name"]] = res
        return res["metadata"]["name"]

    def approve(self, name: str, approver: str) -> None:
        self.items[name]["spec"].update(approved=True, approvedBy=approver)

    def deny(self, name: str, approver: str) -> None:
        self.items[name]["spec"].update(denied=True, approvedBy=approver)


class KubeActionSink:
    def __init__(self, namespace: str) -> None:
        from kubernetes import client, config

        try:
            config.load_incluster_config()
        except config.ConfigException:
            config.load_kube_config()
        self.api = client.CustomObjectsApi()
        self.namespace = namespace

    def submit(self, request: ActionRequest, expires_in_seconds: int) -> str:
        body = build_resource(request, self.namespace, expires_in_seconds)
        self.api.create_namespaced_custom_object(GROUP, VERSION, self.namespace, PLURAL, body)
        return body["metadata"]["name"]

    def _patch(self, name: str, spec: dict) -> None:
        self.api.patch_namespaced_custom_object(
            GROUP, VERSION, self.namespace, PLURAL, name, {"spec": spec}
        )

    def approve(self, name: str, approver: str) -> None:
        self._patch(name, {"approved": True, "approvedBy": approver})

    def deny(self, name: str, approver: str) -> None:
        self._patch(name, {"denied": True, "approvedBy": approver})
