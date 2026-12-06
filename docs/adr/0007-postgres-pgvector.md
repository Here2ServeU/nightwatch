# ADR 0007: PostgreSQL with pgvector

Status: Accepted · 2026-12-06

## Context

We need incidents, an append-only audit log, tenants, usage and runbook search.

## Decision

One PostgreSQL database with pgvector. In-cluster for dev; managed (RDS, Cloud SQL, Azure Database for PostgreSQL) in production, all of which support pgvector.

## Consequences

No separate vector database to secure, back up and pay for.
