# Runbook: the night watch captain is down

## When the agent is not running
## Check
`kubectl -n nightwatch describe pod -l app.kubernetes.io/name=nightwatch-agent` and logs. Common causes: database not ready, bad secret key name, image pull error.
## Why this is not an emergency for alerts
Alerts wait on NATS for up to 7 days and are processed when the agent returns.
