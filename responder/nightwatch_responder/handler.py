"""Kopf operator: watch NightWatchAction resources and carry out allowed ones.

Run locally:  kopf run -m nightwatch_responder.handler --namespace nightwatch
In cluster:   the Helm chart runs it with its own narrow ServiceAccount.
"""

import logging
import os
from typing import Any

import kopf
from kubernetes import client, config
from kubernetes.client.exceptions import ApiException

from nightwatch_responder.policy import QUARANTINE_LABEL, decide, quarantine_policy

log = logging.getLogger("nightwatch.responder")
DRY_RUN_FORCED = os.getenv("NIGHTWATCH_FORCE_DRY_RUN", "true") == "true"  # the kill switch


@kopf.on.startup()
def configure(settings: kopf.OperatorSettings, **_: object) -> None:
    try:
        config.load_incluster_config()
    except config.ConfigException:
        config.load_kube_config()
    settings.posting.level = logging.INFO
    settings.persistence.finalizer = "nightwatch.io/responder"


@kopf.on.create("nightwatch.io", "v1alpha1", "nightwatchactions")
def on_create(**kwargs: Any) -> None:
    reconcile(kwargs["spec"], kwargs["status"], kwargs["patch"], kwargs["name"])


@kopf.on.update("nightwatch.io", "v1alpha1", "nightwatchactions", field="spec")
def on_update(**kwargs: Any) -> None:
    reconcile(kwargs["spec"], kwargs["status"], kwargs["patch"], kwargs["name"])


@kopf.timer("nightwatch.io", "v1alpha1", "nightwatchactions", interval=30, idle=0)
def on_timer(**kwargs: Any) -> None:
    """Expire unanswered requests: no answer before the timeout means no."""
    reconcile(kwargs["spec"], kwargs["status"], kwargs["patch"], kwargs["name"])


def reconcile(spec: kopf.Spec, status: kopf.Status, patch: kopf.Patch, name: str) -> None:
    if status.get("phase") in {"Done", "Expired", "Denied", "Refused", "Failed"}:
        return
    verdict = decide(dict(spec))
    if verdict.decision == "wait":
        patch.status["phase"] = "WaitingApproval"
        patch.status["message"] = verdict.reason
        return
    if verdict.decision != "execute":
        patch.status["phase"] = verdict.decision.capitalize()
        patch.status["message"] = verdict.reason
        log.info("action %s %s: %s", name, verdict.decision, verdict.reason)
        return

    dry_run = bool(spec.get("dryRun", True)) or DRY_RUN_FORCED
    try:
        message = execute(spec["action"], spec.get("targetNamespace"), spec["target"], dry_run)
    except ApiException as exc:
        patch.status["phase"] = "Failed"
        patch.status["message"] = f"kubernetes said {exc.status}: {exc.reason}"
        log.warning("action %s failed: %s", name, exc)
        return
    patch.status["phase"] = "Done"
    patch.status["dryRun"] = dry_run
    patch.status["message"] = message
    log.info("action %s done (dry_run=%s): %s", name, dry_run, message)


def execute(action: str, namespace: str | None, target: str, dry_run: bool) -> str:
    core, apps, net = client.CoreV1Api(), client.AppsV1Api(), client.NetworkingV1Api()
    run = "All" if dry_run else None
    prefix = "[dry run] " if dry_run else ""

    if action == "quarantine_pod":
        assert namespace
        try:
            net.create_namespaced_network_policy(
                namespace, quarantine_policy(namespace), dry_run=run
            )
        except ApiException as exc:
            if exc.status != 409:  # already exists is fine
                raise
        core.patch_namespaced_pod(
            target, namespace, {"metadata": {"labels": {QUARANTINE_LABEL: "true"}}}, dry_run=run
        )
        return f"{prefix}pod {namespace}/{target} isolated (all traffic denied)"

    if action == "delete_pod":
        assert namespace
        core.delete_namespaced_pod(target, namespace, dry_run=run)
        return f"{prefix}pod {namespace}/{target} deleted"

    if action == "scale_to_zero":
        assert namespace
        apps.patch_namespaced_deployment_scale(
            target, namespace, {"spec": {"replicas": 0}}, dry_run=run
        )
        return f"{prefix}deployment {namespace}/{target} scaled to 0"

    if action == "cordon_node":
        core.patch_node(target, {"spec": {"unschedulable": True}}, dry_run=run)
        return f"{prefix}node {target} cordoned (no new pods will land there)"

    if action == "revoke_sa_tokens":
        assert namespace
        secrets = core.list_namespaced_secret(
            namespace, field_selector="type=kubernetes.io/service-account-token"
        )
        revoked = 0
        for secret in secrets.items:
            annotations = secret.metadata.annotations or {}
            if annotations.get("kubernetes.io/service-account.name") == target:
                core.delete_namespaced_secret(secret.metadata.name, namespace, dry_run=run)
                revoked += 1
        return (
            f"{prefix}{revoked} long-lived token(s) for {namespace}/{target} revoked; "
            "restart its pods to rotate short-lived tokens"
        )

    if action == "recommend_rollback":
        return f"rollback of {namespace}/{target} recommended; open a GitOps pull request to apply"

    raise ValueError(f"unknown action {action}")
