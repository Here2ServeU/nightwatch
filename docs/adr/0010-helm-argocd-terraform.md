# ADR 0010: Helm and Argo CD for delivery; Terraform for clusters

Status: Accepted · 2026-12-06

## Context

The same product must install the same way on five platforms.

## Decision

One Helm chart with a values file per platform. Argo CD keeps clusters in sync with main. Terraform creates the clusters and cloud pieces only; it does not manage in-cluster apps.

## Consequences

Two tools to learn, each doing the job it is best at.
