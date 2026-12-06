# ADR 0001: Python for the agent and the responder

Status: Accepted · 2026-12-06

## Context

Learners range from complete beginners to principal engineers. The agent needs mature Kubernetes, NATS, PostgreSQL and HTTP clients. The responder needs a simple operator framework.

## Decision

Use Python 3.12 for both: FastAPI and pydantic for the agent, kopf for the responder. One language keeps the course readable.

## Consequences

Go would give smaller images and faster start-up. If the responder ever needs high throughput, rewrite it in Go behind the same CRD; the agent does not change.
