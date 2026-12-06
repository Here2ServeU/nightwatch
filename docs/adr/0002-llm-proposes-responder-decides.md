# ADR 0002: The LLM proposes, the responder decides

Status: Accepted · 2026-12-06

## Context

A model can be wrong, can be tricked by injected text, and can produce actions nobody planned. Letting it run commands would make it the most dangerous identity in the cluster.

## Decision

The model may only name one action from a typed allowlist. The agent turns that into a NightWatchAction resource. A separate responder with its own narrow ServiceAccount re-checks the request and carries it out.

## Consequences

Some useful free-form actions are impossible by design. New actions require code, a test, a CRD enum change and this ADR's successor.
