#!/usr/bin/env bash
# DEMO (safe): someone hands a ServiceAccount cluster-admin. On kind there is no audit
# webhook, so we post the same audit event the API server would send.
source "$(dirname "$0")/lib.sh"
kubectl -n "$NS" port-forward svc/nightwatch-agent 18080:8080 >/dev/null 2>&1 &
PF=$!; trap 'kill $PF' EXIT; sleep 2
curl -fsS -X POST localhost:18080/api/ingest/audit -H 'content-type: application/json' \
  -d '{"verb":"create","user":{"username":"intern@example.com"},"objectRef":{"resource":"clusterrolebindings","name":"give-me-admin"}}'
echo; green "risky RBAC change reported"
