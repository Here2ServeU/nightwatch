# ADR 0003: Three action tiers with default-no

Status: Accepted · 2026-12-06

## Context

Some responses must be instant (isolate a miner). Others can hurt production (delete a pod, cordon a node).

## Decision

Auto: quarantine and notify. Ask first: delete pod, scale to zero, cordon node, revoke ServiceAccount tokens, recommend rollback. Never: anything that deletes data, changes cloud IAM or disables logging. Unanswered requests expire; silence means no.

## Consequences

Quarantine is reversible (remove the label). Teams that want more automation must change the tier table in both agent and responder, which is reviewed.
