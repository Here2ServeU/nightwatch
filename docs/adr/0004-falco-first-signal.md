# ADR 0004: Falco is the first watchtower

Status: Accepted · 2026-12-06

## Context

We need runtime visibility on every platform: EKS, GKE, AKS, OpenShift and kind.

## Decision

Use Falco with the modern eBPF driver and Falcosidekick publishing to NATS. Add audit events, Trivy and Kyverno at v0.9.

## Consequences

Falco needs privileged access to the kernel; on OpenShift it needs the privileged SCC. That privilege lives in the Falco DaemonSet, never in NightWatch.
