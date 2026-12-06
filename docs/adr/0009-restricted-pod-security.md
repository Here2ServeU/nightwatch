# ADR 0009: Restricted pod security from v0.1

Status: Accepted · 2026-12-06

## Context

Security products must not become the weak spot. OpenShift's restricted-v2 SCC rejects pods that ask for root or privileges.

## Decision

Every NightWatch pod runs as non-root with a read-only root filesystem, no privilege escalation, all capabilities dropped and the RuntimeDefault seccomp profile. On OpenShift the chart lets the platform pick the UID.

## Consequences

Writable paths are explicit emptyDir mounts (/tmp, Next.js cache).
