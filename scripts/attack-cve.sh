#!/usr/bin/env bash
# DEMO (safe): report a critical vulnerability in the shop/web deployment, the way the
# Trivy Operator would. NightWatch recommends a rollback and rings the bell for a yes.
source "$(dirname "$0")/lib.sh"
kubectl -n "$NS" port-forward svc/nightwatch-agent 18083:8080 >/dev/null 2>&1 &
PF=$!; trap 'kill $PF' EXIT; sleep 2
curl -fsS -X POST localhost:18083/api/ingest/trivy -H 'content-type: application/json' -d '{
  "metadata": {"namespace": "shop", "labels": {"trivy-operator.resource.name": "web",
               "trivy-operator.resource.kind": "Deployment"}},
  "report": {"summary": {"criticalCount": 1, "highCount": 2},
             "artifact": {"repository": "registry.example.com/shop/web", "tag": "1.4.2"}}}'
echo; green "critical CVE reported: check Slack for the approval request"
