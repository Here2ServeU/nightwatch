#!/usr/bin/env bash
# Stays affordable: what is running, what it asks for, and the AI usage so far.
source "$(dirname "$0")/lib.sh"
orange "requested CPU and memory in $NS"
kubectl -n "$NS" get pods -o custom-columns='POD:.metadata.name,CPU:.spec.containers[*].resources.requests.cpu,MEM:.spec.containers[*].resources.requests.memory'
kubectl -n "$NS" port-forward svc/nightwatch-agent 18082:8080 >/dev/null 2>&1 &
PF=$!; trap 'kill $PF' EXIT; sleep 2
orange "AI usage, last 30 days"; curl -fsS localhost:18082/api/usage; echo
orange "monthly cloud estimate: see docs/cost-model.md (practice numbers until you measure)"
