# World map sheet: the Castle with a Night Watch

One world, one metaphor, one color code, used the same way in the README, lessons, diagrams, scripts and posts.

| # | Castle home | Plain words | Real term | Icon | Color + shape | Folder | Tag |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | Castle grounds | where everything lives | Kubernetes cluster (kind, EKS, GKE, AKS, OpenShift) | ground line | navy base | `scripts/kind-*`, `infra/` | v0.1 |
| 1 | Watchtower | hears the alarms | Falco + Falcosidekick | tower | blue + rounded box (data) | `deploy/helm/nightwatch/values.yaml` (falco) | v0.1 |
| 2 | Messenger road | carries every alarm safely | NATS JetStream | road | blue + rounded box | `agent/nightwatch/bus.py` | v0.1 |
| 3 | Scribe's ledger | remembers everything, in ink | PostgreSQL + append-only audit log | book | blue + rounded box | `agent/migrations/`, `store.py` | v0.2 |
| 4 | Captain's eyes | looks around, never touches | read-only Kubernetes API enrichment | eye | green + check (safe) | `agent/nightwatch/enrich.py` | v0.3 |
| 5 | Captain's judgment | explains in plain words | LLM triage, typed output, rules backup | lightbulb | yellow + spark (insight) | `triage.py`, `rules.py` | v0.4 |
| 6 | Gatekeeper | one door for every model | LiteLLM proxy with fallback and budget | gate | orange + arrow | `gateway.py`, `templates/gateway.yaml` | v0.4 |
| 7 | Gate inspection | nothing bad gets in | CI, scans, SBOM, cosign | magnifier | green + check | `.github/workflows/` | v0.5 |
| 8 | Royal library | reads the runbooks | runbook search (keyword / pgvector) | books | blue + rounded box | `runbooks.py`, `docs/runbooks/` | v0.6 |
| 9 | Library guard | refuses whispers | prompt-injection guard | shield | red-coral + triangle (risk) | `guard.py` | v0.6 |
| 10 | The bell | asks a human | Slack approvals, signed, default-no | bell | orange + arrow (do this now) | `approvals.py` | v0.7 |
| 11 | Guards' hands | closes the gate | responder operator, NightWatchAction CRD | hands | orange + arrow | `responder/`, `crds/` | v0.8 |
| 12 | Isolation room | locked, alive, reversible | quarantine NetworkPolicy + sticky label | locked door | red-coral + triangle → green + check when released | `policies/` | v0.8 |
| 13 | Outer towers | see from every side | audit logs, Trivy Operator, Kyverno | three towers | blue + rounded box | `sources/`, `reports.py` | v0.9 |
| 14 | Night-watch log | watches the watchers | metrics, traces, SLO, alerts | logbook + gauge | yellow + spark | `telemetry.py`, `templates/monitoring.yaml` | v0.10 |
| 15 | Every kingdom | runs anywhere | Terraform EKS/GKE/AKS, OpenShift values, Argo CD | four flags | navy base | `infra/`, `deploy/argocd/` | v0.11 |
| 16 | Royal charter | ready for many towns | tenants, keys, plans, metering | scroll | orange + arrow | `tenants.py` | v1.0 |
| 17 | Map room | see the whole story | dashboard | map | all meaning colors with shapes | `dashboard/` | v1.0 |

**Brand:** navy #12172B base, orange #F08A2B accent, Inter. ORANGE + arrow = do this now · BLUE + rounded box = data · GREEN + check = safe, done · RED-CORAL + triangle = risk (sparingly) · YELLOW + spark = insight. Always pair color with shape.

**The one sentence:** the AI proposes; only the guard acts.
