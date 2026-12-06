# Threat model (STRIDE)

Scope: NightWatch agent, responder, gateway, database, dashboard and the NightWatchAction CRD.

| Threat | Example | Control |
| --- | --- | --- |
| Spoofing | Fake Slack approval | HMAC signature check with signing secret, 5-minute window |
| Spoofing | Fake dashboard user | API key per tenant, hashed; dashboard not exposed without SSO |
| Tampering | Attacker edits audit history | Append-only trigger on `audit_log`; export to SIEM |
| Tampering | Attacker edits a NightWatchAction to approve itself | Only agent and responder SAs can patch; responder re-checks tier from its own table |
| Repudiation | "I never approved that" | Approver Slack ID stored on the resource and in the audit log |
| Information disclosure | Model provider sees cluster details | Gateway can route to a local model; prompts contain no secrets; data minimized to the alert |
| Denial of service | Alert flood exhausts the budget | NATS back-pressure; daily token cap; rule-based fallback |
| Elevation of privilege | Prompt injection makes the AI delete things | Typed allowlist, injection guard, read-only agent, separate responder, protected namespaces |
| Elevation of privilege | Compromised agent pod | Agent SA cannot touch pods, nodes or secrets; can only create requests that still pass responder checks |

Residual risks are tracked in `diligence/known-risks.md`.
