# Security posture

- Least privilege: agent read-only; responder limited to allowlisted verbs.
- Supply chain: pinned dependencies, Dependabot, gitleaks, pip-audit, npm audit, Trivy (code, config, images), SBOM, keyless cosign signatures.
- Runtime: non-root, read-only root filesystem, no privilege escalation, seccomp RuntimeDefault.
- Data: tenant ID on every table; API keys hashed; append-only audit log.
- AI: typed allowlist, injection guard, schema validation, budget caps, fallback to rules, golden-incident evals in CI.
