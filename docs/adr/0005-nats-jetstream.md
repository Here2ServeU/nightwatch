# ADR 0005: NATS JetStream between watchtowers and the agent

Status: Accepted · 2026-12-06

## Context

Alert bursts (a scanner, a noisy rule) must not drop alerts or overload the agent, and agent restarts must not lose alerts.

## Decision

Publish alerts to a JetStream stream with 7-day retention. The agent uses a durable pull consumer and acknowledges only after an incident is saved.

## Consequences

One more component to run. In exchange: back-pressure, replay and zero-loss restarts.
