# NightWatch: a 24/7 AI security engineer for Kubernetes

**It watches your clusters all night, explains every alarm in plain words, closes the gate on real threats in seconds, and asks you before anything risky.** Runs on EKS, GKE, AKS and OpenShift, and on your laptop with kind.

[PLACEHOLDER: record the v1.0 demo GIF: fake miner starts → quarantined → Slack approval → dashboard]

```bash
make up            # kind + images + NightWatch, one command
make attack-miner  # a safe, fake crypto miner
```

Within seconds\* the fake miner pod is cut off from the network, the dashboard shows a plain-words explanation, and the audit log records every step.

---

## The castle map

NightWatch lives in a castle. Every part has a home, a plain name and a real name.

```mermaid
flowchart LR
  W["🗼 Watchtowers<br/>Falco · audit · Trivy · Kyverno"] --> R["🛣️ Messenger road<br/>NATS JetStream"]
  R --> C["🧭 Night watch captain<br/>AI agent · READ-ONLY"]
  C --> L[("📜 Scribe's ledger<br/>PostgreSQL + pgvector")]
  C --> G["🚪 Gatekeeper<br/>LiteLLM + fallback model"]
  C -- ask first --> B["🔔 The bell<br/>Slack approval"]
  C -- auto --> H["🛡️ Guards' hands<br/>responder · only writer"]
  B -- approved --> H
  H --> P["🏰 Your workloads"]
  L --> M["🗺️ Map room<br/>dashboard"]
```

| Castle home | Plain words | Real term | Folder | Built at |
| --- | --- | --- | --- | --- |
| Watchtowers | hear the alarms | Falco, audit logs, Trivy Operator, Kyverno | `deploy/helm`, `policies/` | v0.1, v0.9 |
| Scribe's ledger | remember everything | PostgreSQL + append-only audit log | `agent/migrations` | v0.2 |
| Captain's eyes | look around | read-only Kubernetes API enrichment | `agent/nightwatch/enrich.py` | v0.3 |
| Captain's judgment | explain it | LLM triage with typed output | `agent/nightwatch/triage.py` | v0.4 |
| Gate inspection | nothing bad gets in | CI scans, SBOM, signed images | `.github/workflows` | v0.5 |
| Royal library | read the runbooks | runbook search + injection guard | `agent/nightwatch/runbooks.py`, `guard.py` | v0.6 |
| The bell | ask the captain | Slack approvals, no answer = no | `agent/nightwatch/approvals.py` | v0.7 |
| Guards' hands | close the gate | responder operator, allowlisted actions | `responder/` | v0.8 |
| Night-watch log | watch the watchers | OpenTelemetry, SLO, runbooks | `agent/nightwatch/telemetry.py` | v0.10 |
| Every kingdom | run anywhere | Terraform for EKS, GKE, AKS; OpenShift values | `infra/`, `deploy/` | v0.11 |
| Royal charter | ready to sell | tenants, API keys, metering, dashboard | `agent/nightwatch/tenants.py`, `dashboard/` | v1.0 |

## The safety model (the most important part)

**The AI proposes. Only the responder can act.** The AI picks one action from a short typed list. It cannot write commands, invent actions, or touch protected namespaces.

| Tier | Actions | Who decides |
| --- | --- | --- |
| ✓ Auto | quarantine a pod (deny all its traffic), notify | The agent, then it tells you |
| → Ask first | delete pod, scale to zero, cordon node, revoke ServiceAccount tokens, recommend rollback | A human "yes" in Slack; **no answer means no** |
| ▲ Never | delete namespaces or data, change cloud IAM, disable logging or NightWatch | Humans only, outside NightWatch |

The kill switch: `--set safety.dryRun=true` makes every action a dry run. **Dry run is the default.**

## The three stays

| Stay | How NightWatch does it | Check it |
| --- | --- | --- |
| ✓ Up | `/healthz` and `/readyz`; alerts wait on NATS if the agent restarts; SLO: 95% of alerts triaged within 60 s\* | `make check-up` |
| ✓ Affordable | runs on a 2-node cluster\*; cost tags on every cloud resource; daily AI token cap per tenant; rules take over when the budget is spent; `make down` removes everything; about $[VERIFY]/month in dev | `make cost` |
| ✓ Secure | read-only brain, narrow responder, non-root, read-only filesystem, no secrets in code, OIDC to clouds, pinned and scanned dependencies, signed images, append-only audit log | `make check-secure` |

## Run it

| Where | Command | Notes |
| --- | --- | --- |
| Laptop (kind) | `make up` | needs Docker, kind, kubectl, helm |
| Watchtowers | `make watchtowers` | Trivy Operator, Kyverno, castle rules |
| EKS / GKE / AKS | `terraform -chdir=infra/envs/eks-dev apply` then `make deploy PLATFORM=eks` | see `docs/runbooks/install-cloud.md` |
| OpenShift | `make deploy PLATFORM=openshift` | see `docs/runbooks/install-openshift.md` |
| Tear down | `make down` (or `PLATFORM=eks make down`) | do this when you finish |

Turn on the AI: put a model key in the `nightwatch-gateway` secret (for example `OPENAI_API_KEY`) and set the model names in `values.yaml` under `gateway.models`. Without a key, NightWatch uses rule-based triage.

## Build it from zero (the course)

Start at Module 1. Your map starts empty. Each lesson names the exact files its block adds, so you can build them yourself and compare with this repo.

- Lessons: [`docs/lessons/`](docs/lessons/) (one per module, with build-along sheets)
- Recording scripts: [`course/`](course/) (5–7 minute teleprompter sections)
- Course pack: [`docs/course/`](docs/course/) (world map, blueprint, demo moments, labs, quiz)
- Progress: [`PROGRESS.md`](PROGRESS.md)

## Docs

[Architecture](docs/ARCHITECTURE.md) · [Decisions (ADRs)](docs/adr/) · [Runbooks](docs/runbooks/) · [Threat model](docs/threat-model.md) · [SOC 2 controls map](docs/compliance/soc2-controls.md) · [Cost model](docs/cost-model.md) · [Diligence folder](docs/diligence/) · [Security policy](SECURITY.md)

---

Numbers marked \* are practice targets until measured in your environment.

**Learn the full method in the Founding Membership** at [emmanuelnaweji.com](https://emmanuelnaweji.com). Secure AI. Lower cost.

© 2026 Emmanuel Naweji. All rights reserved. Education and training use only.
