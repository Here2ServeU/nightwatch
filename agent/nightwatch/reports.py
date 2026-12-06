"""More watchtowers: read Trivy VulnerabilityReports and Kyverno PolicyReports.

Reports are cluster objects, not events, so we poll them and remember what we
already raised (by uid + resourceVersion) to avoid duplicate incidents.
"""

import asyncio
import logging
from collections.abc import Iterable

from nightwatch.models import Alert, Source
from nightwatch.sources import normalize

log = logging.getLogger(__name__)

TRIVY = ("aquasecurity.github.io", "v1alpha1", "vulnerabilityreports")
KYVERNO = ("wgpolicyk8s.io", "v1alpha2", "policyreports")


class ReportWatch:
    def __init__(self, tenant_id: str, cluster: str) -> None:
        self.tenant_id = tenant_id
        self.cluster = cluster
        self.seen: set[str] = set()

    def from_trivy_items(self, items: Iterable[dict]) -> list[Alert]:
        alerts = []
        for item in items:
            key = self._key(item)
            if key in self.seen:
                continue
            self.seen.add(key)
            alert = normalize(Source.TRIVY, item, tenant_id=self.tenant_id, cluster=self.cluster)
            if alert:
                alerts.append(alert)
        return alerts

    def from_policy_reports(self, items: Iterable[dict]) -> list[Alert]:
        alerts = []
        for report in items:
            for i, result in enumerate(report.get("results") or []):
                key = f"{self._key(report)}/{i}"
                if key in self.seen:
                    continue
                self.seen.add(key)
                alert = normalize(
                    Source.KYVERNO, result, tenant_id=self.tenant_id, cluster=self.cluster
                )
                if alert:
                    alerts.append(alert)
        return alerts

    @staticmethod
    def _key(item: dict) -> str:
        meta = item.get("metadata") or {}
        return f"{meta.get('uid', meta.get('name'))}@{meta.get('resourceVersion', '0')}"


async def poll_reports(
    watch: ReportWatch,
    handle,
    stop: asyncio.Event,  # type: ignore[no-untyped-def]
    interval: int = 300,
) -> None:
    from kubernetes import client
    from kubernetes.client.exceptions import ApiException

    api = client.CustomObjectsApi()
    while not stop.is_set():
        for group, version, plural in (TRIVY, KYVERNO):
            try:
                body = api.list_cluster_custom_object(group, version, plural)
            except ApiException as exc:
                log.debug("%s not installed or not readable: %s", plural, exc.status)
                continue
            items = body.get("items", [])
            alerts = (
                watch.from_trivy_items(items)
                if plural == TRIVY[2]
                else watch.from_policy_reports(items)
            )
            for alert in alerts:
                await handle(alert)
        try:
            await asyncio.wait_for(stop.wait(), timeout=interval)
        except TimeoutError:
            pass
