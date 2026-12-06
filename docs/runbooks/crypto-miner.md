# Runbook: crypto miner detected

## When a miner process or pool connection appears
Mining burns CPU and money and usually means a compromised image, a stolen credential or an exposed dashboard.

## Contain
NightWatch quarantines the pod automatically (all traffic denied). Then approve, in Slack:
1. scale the owning deployment to zero, or delete the pod if it is a one-off;
2. revoke the ServiceAccount tokens it used.

## Find the way in
- Which image? Is it from your registry and signed?
- Which ServiceAccount, and what can it do? `kubectl auth can-i --list --as system:serviceaccount:<ns>:<sa>`
- Any exposed services or dashboards in that namespace?

## Prevent
Kyverno: allow images only from your registry, require signatures, require CPU limits.
