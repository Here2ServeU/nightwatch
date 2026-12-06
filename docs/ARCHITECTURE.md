# Architecture

**The AI proposes; only the narrow responder can act.** Every design choice below protects that sentence.

## The journey of one alarm

```mermaid
sequenceDiagram
  participant F as Falco (watchtower)
  participant N as NATS (messenger road)
  participant A as Agent (captain, read-only)
  participant K as Kubernetes API
  participant G as Gateway (LiteLLM)
  participant DB as PostgreSQL (ledger)
  participant S as Slack (the bell)
  participant R as Responder (guards' hands)
  F->>N: alert on alerts.falco
  N->>A: pull, durable consumer
  A->>DB: incident + audit "alert_received"
  A->>K: read pod, owner, events (get/list only)
  A->>A: injection guard scans untrusted text
  A->>G: triage prompt (fenced data) within token budget
  G-->>A: JSON triage (or rules take over)
  A->>A: validate schema + allowlist + tier
  alt auto tier (quarantine)
    A->>K: create NightWatchAction (approved=true)
  else ask tier
    A->>K: create NightWatchAction (approved=false, expiresAt)
    A->>S: approval message
    S-->>A: signed interaction (approve / deny)
    A->>K: patch approved=true or denied=true
  end
  R->>K: watch NightWatchAction, re-check policy, act (or dry run)
  R->>K: status Done / Expired / Denied / Refused
```

## Parts

| Part | Runs as | Can read | Can write |
| --- | --- | --- | --- |
| Falco + Falcosidekick | DaemonSet + Deployment | kernel events | NATS subject `alerts.falco` |
| NATS JetStream | StatefulSet | | stream `NIGHTWATCH`, 7-day retention |
| Agent | Deployment, SA `nightwatch-agent` | pods, events, nodes, workloads, Trivy and Kyverno reports | only `NightWatchAction` objects in its namespace |
| Gateway | Deployment, no SA token | | outbound calls to the model provider |
| PostgreSQL | StatefulSet (dev) or managed (prod) | | its own data |
| Responder | Deployment, SA `nightwatch-responder` | `NightWatchAction` | pods (patch, delete), nodes (patch), deployments/scale, SA token secrets (delete), NetworkPolicies (create) |
| Dashboard | Deployment, no SA token | agent API with an API key | nothing |

## Trust boundaries

1. **Untrusted text → agent.** Alert messages, pod names, image names, events and runbooks can be written by an attacker. They are fenced, scanned and never treated as instructions.
2. **Model → agent.** Model output is parsed as JSON, validated against a schema, and mapped onto an allowlist. Unknown actions become `notify`.
3. **Agent → responder.** The responder re-checks every request against its own allowlist, tier table, protected namespaces and expiry. The agent cannot downgrade a tier.
4. **Slack → agent.** Every interaction is verified with the signing secret and a 5-minute timestamp window.
5. **Tenants.** Every table carries `tenant_id`; API keys map to exactly one tenant and are stored hashed.

## Failure modes

| Failure | What happens |
| --- | --- |
| Agent restarts | Unacknowledged alerts stay on NATS and are redelivered |
| Model down or slow | Fallback model, then rule-based triage |
| Daily token budget spent | Rule-based triage until midnight UTC |
| Nobody answers Slack | Request expires; responder marks it Expired; nothing happens |
| Responder down | Requests wait; timer expires stale ones on restart |
| Database down | Agent readiness fails; alerts wait on NATS |
