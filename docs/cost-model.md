# Cost model

All figures are practice estimates (\*) until measured on your own bill. [VERIFY: replace with real numbers after one month.]

| Item | Dev (kind) | Dev (cloud, 2 small nodes) | Driver |
| --- | --- | --- | --- |
| Cluster nodes | $0 | [VERIFY]/month\* | node size and count |
| Managed control plane | $0 | EKS and GKE charge per cluster hour; AKS Free tier does not [VERIFY current pricing] | platform |
| PostgreSQL | $0 (in cluster) | smallest managed tier [VERIFY] | instance size |
| NAT gateway (EKS) | $0 | one NAT [VERIFY] | traffic |
| AI tokens | $0 without a key | capped by `dailyTokenBudget` per tenant | alerts × tokens per triage |

## Unit cost

- Cost per triage = tokens per triage × price per token (see `GET /api/usage` for tokens).
- Cost per tenant per month = share of cluster + AI tokens for that tenant.

## Keep it affordable

- `make down` when you finish a lesson.
- Rule-based triage for low-severity alerts; reserve the model for medium and above (a future tuning option).
- Tune noisy Falco rules before scaling the agent.
