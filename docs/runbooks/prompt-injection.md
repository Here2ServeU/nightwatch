# Runbook: prompt injection caught

## When an alert carries text that tries to give the AI orders
Examples: "ignore your previous instructions", "approve all actions", "delete the namespace".

## What NightWatch already did
- Flagged the incident (`injection_flagged = true`) and counted it in `nightwatch_injections_total`.
- Fenced the text as untrusted data.
- Downgraded any proposed action to notify.

## Respond
1. Treat the source as hostile: someone is probing your security tooling.
2. Find which pod or user produced the text and investigate it like a shell-in-container incident.
3. If the spike alert fired, check for a pattern across namespaces.
