"""The scribe's ledger: incidents, the append-only audit log, and usage.

MemoryStore runs tests and laptop demos with no database.
PostgresStore is used whenever NIGHTWATCH_DATABASE_URL is set.
"""

import json
import os
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Protocol

from nightwatch.models import Incident, IncidentStatus, now

MIGRATIONS = Path(
    os.getenv("NIGHTWATCH_MIGRATIONS", Path(__file__).resolve().parent.parent / "migrations")
)


class Store(Protocol):
    async def save_incident(self, incident: Incident) -> None: ...
    async def get_incident(self, tenant_id: str, incident_id: str) -> Incident | None: ...
    async def list_incidents(self, tenant_id: str, limit: int = 50) -> list[Incident]: ...
    async def audit(
        self, tenant_id: str, actor: str, event: str, detail: dict, incident_id: str | None = None
    ) -> None: ...
    async def record_usage(self, tenant_id: str, kind: str, quantity: int) -> None: ...
    async def tokens_used_today(self, tenant_id: str) -> int: ...
    async def usage_summary(self, tenant_id: str, days: int = 30) -> dict[str, int]: ...


class MemoryStore:
    def __init__(self) -> None:
        self.incidents: dict[str, Incident] = {}
        self.audit_log: list[dict] = []
        self.usage: list[dict] = []

    async def save_incident(self, incident: Incident) -> None:
        incident.updated_at = now()
        self.incidents[incident.id] = incident.model_copy(deep=True)

    async def get_incident(self, tenant_id: str, incident_id: str) -> Incident | None:
        found = self.incidents.get(incident_id)
        return found if found and found.tenant_id == tenant_id else None

    async def list_incidents(self, tenant_id: str, limit: int = 50) -> list[Incident]:
        mine = [i for i in self.incidents.values() if i.tenant_id == tenant_id]
        return sorted(mine, key=lambda i: i.created_at, reverse=True)[:limit]

    async def audit(
        self, tenant_id: str, actor: str, event: str, detail: dict, incident_id: str | None = None
    ) -> None:
        self.audit_log.append(
            {
                "tenant_id": tenant_id,
                "actor": actor,
                "event": event,
                "detail": detail,
                "incident_id": incident_id,
                "at": now(),
            }
        )

    async def record_usage(self, tenant_id: str, kind: str, quantity: int) -> None:
        self.usage.append({"tenant_id": tenant_id, "kind": kind, "quantity": quantity, "at": now()})

    async def tokens_used_today(self, tenant_id: str) -> int:
        start = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0)
        return sum(
            u["quantity"]
            for u in self.usage
            if u["tenant_id"] == tenant_id and u["kind"] == "tokens" and u["at"] >= start
        )

    async def usage_summary(self, tenant_id: str, days: int = 30) -> dict[str, int]:
        since = now() - timedelta(days=days)
        out: dict[str, int] = {}
        for u in self.usage:
            if u["tenant_id"] == tenant_id and u["at"] >= since:
                out[u["kind"]] = out.get(u["kind"], 0) + u["quantity"]
        return out


class PostgresStore:
    def __init__(self, dsn: str) -> None:
        from psycopg_pool import AsyncConnectionPool

        self.pool = AsyncConnectionPool(dsn, min_size=1, max_size=5, open=False)

    async def open(self) -> None:
        await self.pool.open()
        async with self.pool.connection() as conn:
            for sql_file in sorted(MIGRATIONS.glob("*.sql")):
                await conn.execute(sql_file.read_text())

    async def close(self) -> None:
        await self.pool.close()

    async def save_incident(self, incident: Incident) -> None:
        incident.updated_at = now()
        severity = incident.triage.severity if incident.triage else incident.alert.severity
        async with self.pool.connection() as conn:
            await conn.execute(
                """INSERT INTO incidents (id, tenant_id, cluster, status, severity, rule, body,
                                          created_at, updated_at)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                   ON CONFLICT (id) DO UPDATE SET status = EXCLUDED.status,
                       severity = EXCLUDED.severity, body = EXCLUDED.body,
                       updated_at = EXCLUDED.updated_at""",
                (
                    incident.id,
                    incident.tenant_id,
                    incident.cluster,
                    incident.status.value,
                    severity.value,
                    incident.alert.rule,
                    incident.model_dump_json(),
                    incident.created_at,
                    incident.updated_at,
                ),
            )

    async def get_incident(self, tenant_id: str, incident_id: str) -> Incident | None:
        async with self.pool.connection() as conn:
            cur = await conn.execute(
                "SELECT body FROM incidents WHERE tenant_id = %s AND id = %s",
                (tenant_id, incident_id),
            )
            row = await cur.fetchone()
        return Incident.model_validate(row[0]) if row else None

    async def list_incidents(self, tenant_id: str, limit: int = 50) -> list[Incident]:
        async with self.pool.connection() as conn:
            cur = await conn.execute(
                "SELECT body FROM incidents WHERE tenant_id = %s ORDER BY created_at DESC LIMIT %s",
                (tenant_id, limit),
            )
            rows = await cur.fetchall()
        return [Incident.model_validate(r[0]) for r in rows]

    async def audit(
        self, tenant_id: str, actor: str, event: str, detail: dict, incident_id: str | None = None
    ) -> None:
        async with self.pool.connection() as conn:
            await conn.execute(
                "INSERT INTO audit_log (tenant_id, incident_id, actor, event, detail) "
                "VALUES (%s, %s, %s, %s, %s)",
                (tenant_id, incident_id, actor, event, json.dumps(detail, default=str)),
            )

    async def record_usage(self, tenant_id: str, kind: str, quantity: int) -> None:
        async with self.pool.connection() as conn:
            await conn.execute(
                "INSERT INTO usage_events (tenant_id, kind, quantity) VALUES (%s, %s, %s)",
                (tenant_id, kind, quantity),
            )

    async def tokens_used_today(self, tenant_id: str) -> int:
        async with self.pool.connection() as conn:
            cur = await conn.execute(
                "SELECT COALESCE(SUM(quantity), 0) FROM usage_events "
                "WHERE tenant_id = %s AND kind = 'tokens' AND at >= date_trunc('day', now())",
                (tenant_id,),
            )
            row = await cur.fetchone()
        return int(row[0]) if row else 0

    async def usage_summary(self, tenant_id: str, days: int = 30) -> dict[str, int]:
        async with self.pool.connection() as conn:
            cur = await conn.execute(
                "SELECT kind, SUM(quantity) FROM usage_events WHERE tenant_id = %s "
                "AND at >= now() - make_interval(days => %s) GROUP BY kind",
                (tenant_id, days),
            )
            rows = await cur.fetchall()
        return {k: int(v) for k, v in rows}


def open_statuses() -> set[IncidentStatus]:
    return {IncidentStatus.OPEN, IncidentStatus.WAITING_APPROVAL}
