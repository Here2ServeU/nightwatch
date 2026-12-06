# Security policy

## Reporting a vulnerability

Please do not open a public issue. Email **security@transformed2succeed.com** with:

- what you found and where (file, endpoint, chart value)
- steps to reproduce
- the impact you expect

You will get an acknowledgement within 3 business days and a plan within 10.

## Supported versions

| Version | Supported |
| --- | --- |
| 1.0.x | ✓ |
| < 1.0 | course milestones only |

## How NightWatch protects itself

- The agent's ServiceAccount is read-only on the cluster; only the responder can write, and only allowlisted verbs.
- Model output must match a strict schema and an allowlist; injected instructions are flagged and downgraded.
- Images are built in CI, scanned, shipped with an SBOM and signed with cosign (keyless).
- No secrets in Git: pre-commit and CI run gitleaks; secrets come from Kubernetes Secrets fed by External Secrets in production.
- The audit log table is append-only (updates and deletes are refused by a trigger).
