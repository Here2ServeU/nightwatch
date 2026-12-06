# Known risks

| Risk | Impact | Mitigation today | Plan |
| --- | --- | --- | --- |
| Falco needs privileged access | A Falco compromise reaches the node | Falco runs separately from NightWatch; keep it patched | Track upstream hardening |
| Keyword-based injection guard misses new phrasings | A model could be steered | Allowlist and responder checks still bound the damage | Add a classifier and red-team evals |
| In-memory approval tracking (`pending`) resets on restart | Audit entry lacks incident link after a restart | The resource and approver are still recorded on the CRD | Store pending approvals in PostgreSQL |
| Dashboard has API-key auth only | Shared key risk | Not exposed publicly by default | OIDC SSO |
| Practice numbers in docs | Misleading if quoted | Marked with * and [VERIFY] | Replace after measurement |
| Responder can list Secrets to revoke long-lived ServiceAccount tokens | Listing Secrets returns their contents to the responder | Action is ask-first; the responder accepts no inbound traffic and never logs Secret values | Make revoke_sa_tokens optional per install, or scope it to a label selector |
