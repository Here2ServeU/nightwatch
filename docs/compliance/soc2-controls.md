# SOC 2 controls map (Security, Availability, Confidentiality)

This maps NightWatch features to common SOC 2 criteria as evidence for your own audit. It is not a certification.

| Criteria | Control in NightWatch | Evidence |
| --- | --- | --- |
| CC6.1 Logical access | Least-privilege ServiceAccounts; read-only agent | `deploy/helm/nightwatch/templates/*.yaml`, `make check-secure` |
| CC6.6 External threats | Network policies, quarantine, Kyverno rules | `templates/networkpolicies.yaml`, `policies/` |
| CC6.8 Malicious software | Falco runtime detection, Trivy scanning | Falco rules, VulnerabilityReports |
| CC7.2 Monitoring | Alerts → incidents → audit log; SLO alerting | `audit_log` table, `PrometheusRule nightwatch-slo` |
| CC7.3 Incident evaluation | Triage with severity, cause, blast radius | Incident records |
| CC7.4 Incident response | Tiered actions, approvals, runbooks | NightWatchAction history, `docs/runbooks/` |
| CC8.1 Change management | PR reviews, CODEOWNERS, protected main, signed releases | GitHub settings, `release.yml` |
| A1.2 Availability | Health probes, NATS durability, managed DB backups | Probes, JetStream config, cloud backup policy |
| C1.1 Confidentiality | Secrets outside Git, encryption in transit/at rest (managed DB) | gitleaks in CI, cloud DB settings |
