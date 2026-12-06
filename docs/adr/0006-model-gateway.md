# ADR 0006: One model gateway with fallback and budget

Status: Accepted · 2026-12-06

## Context

Providers change, prices change and outages happen. Air-gapped customers cannot call public APIs.

## Decision

All model calls go through a LiteLLM proxy using logical names (primary, fallback, embedding). A daily token budget per tenant is enforced in the agent; when it is spent or every model fails, rule-based triage takes over.

## Consequences

Triage quality drops to rules during outages, but the night watch never stops watching.
