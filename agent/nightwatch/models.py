"""The shapes every part of the castle agrees on."""

from datetime import UTC, datetime
from enum import StrEnum
from uuid import uuid4

from pydantic import BaseModel, Field


def now() -> datetime:
    return datetime.now(UTC)


class Severity(StrEnum):
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Source(StrEnum):
    FALCO = "falco"
    AUDIT = "audit"
    TRIVY = "trivy"
    KYVERNO = "kyverno"


class Alert(BaseModel):
    """One alarm from a watchtower, normalized."""

    id: str = Field(default_factory=lambda: str(uuid4()))
    tenant_id: str
    cluster: str
    source: Source
    rule: str
    severity: Severity
    message: str
    namespace: str | None = None
    pod: str | None = None
    container: str | None = None
    node: str | None = None
    image: str | None = None
    user: str | None = None
    raw: dict = Field(default_factory=dict)
    observed_at: datetime = Field(default_factory=now)


class Enrichment(BaseModel):
    """What the captain sees when it looks around (read-only)."""

    owner_kind: str | None = None
    owner_name: str | None = None
    service_account: str | None = None
    images: list[str] = Field(default_factory=list)
    labels: dict[str, str] = Field(default_factory=dict)
    recent_events: list[str] = Field(default_factory=list)
    privileged: bool = False
    host_network: bool = False


class Triage(BaseModel):
    """The captain's judgment, in plain words."""

    summary: str
    severity: Severity
    confidence: float = Field(ge=0.0, le=1.0)
    likely_cause: str
    blast_radius: str
    proposed_action: str  # must be an ActionName; validated in triage.py
    reasoning: str
    decided_by: str = "llm"  # llm | rules


class IncidentStatus(StrEnum):
    OPEN = "open"
    CONTAINED = "contained"
    WAITING_APPROVAL = "waiting_approval"
    RESOLVED = "resolved"
    DISMISSED = "dismissed"


class Incident(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    tenant_id: str
    cluster: str
    alert: Alert
    enrichment: Enrichment | None = None
    triage: Triage | None = None
    injection_flagged: bool = False
    status: IncidentStatus = IncidentStatus.OPEN
    created_at: datetime = Field(default_factory=now)
    updated_at: datetime = Field(default_factory=now)
