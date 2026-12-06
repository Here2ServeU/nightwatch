# Runbook: triage SLO burning

## When fewer than 95% of alerts are triaged within 60 seconds
## Check
1. Gateway latency: is the primary model slow? Check gateway logs; fallback should kick in.
2. NATS backlog: `nats stream info NIGHTWATCH` (pending messages).
3. Agent CPU throttling: `kubectl -n nightwatch top pods`.
## Fix
- Slow model: lower `llm_timeout_seconds` or switch the primary to a faster model.
- Backlog from a noisy rule: tune the Falco rule; raise agent replicas to 2.
