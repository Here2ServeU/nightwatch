# ADR 0008: A tenant ID on every table from the first table

Status: Accepted · 2026-12-06

## Context

NightWatch is a product. Adding tenancy later means migrations on live customer data.

## Decision

Every table carries tenant_id. A cluster belongs to exactly one tenant. API keys map to one tenant and are stored as SHA-256 hashes.

## Consequences

Slightly more typing in queries; much safer growth.
