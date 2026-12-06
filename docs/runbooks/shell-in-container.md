# Runbook: shell opened in a container

## When a shell opens in a container
A shell inside a production container is rare. It is either someone debugging by hand or an attacker exploring after a break-in.

## Check
1. Who ran it? `kubectl -n <ns> get events --field-selector involvedObject.name=<pod>` and the audit log entry for `pods/exec`.
2. Is the pod privileged or on the host network? The incident's enrichment shows `privileged` and `host_network`.
3. What did they run? Read the command line in the Falco alert.

## Contain
- Expected debugging: dismiss the incident and ask the person to use ephemeral debug containers next time.
- Unknown person or privileged pod: keep the quarantine (NightWatch does this automatically for privileged pods), then rotate the ServiceAccount tokens (ask-first action).

## Release a quarantine
`kubectl -n <ns> label pod <pod> nightwatch.io/quarantine-` (cluster-admin only; Kyverno blocks everyone else).
