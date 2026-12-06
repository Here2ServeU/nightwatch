# Runbook: risky permission change (RBAC)

## When someone creates or changes a ClusterRoleBinding or RoleBinding
Granting cluster-admin or broad roles is how attackers keep their foothold.

## Check
1. Was it planned? Look for a pull request or change ticket.
2. Who received the role? A ServiceAccount used by a workload is high risk.
3. `kubectl get clusterrolebinding <name> -o yaml`

## Respond
- Planned: dismiss the incident with the change reference.
- Unplanned: remove the binding (human action), revoke tokens for the subject (ask-first action), and review the audit log for what was done with it.
