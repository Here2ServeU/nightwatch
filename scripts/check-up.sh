#!/usr/bin/env bash
# Stays up: every part is running and healthy.
source "$(dirname "$0")/lib.sh"
ok=0
for d in nightwatch-agent nightwatch-responder; do
  if kubectl -n "$NS" rollout status "deploy/$d" --timeout=60s >/dev/null 2>&1; then green "$d running"; else red "$d not ready"; ok=1; fi
done
kubectl -n "$NS" port-forward svc/nightwatch-agent 18081:8080 >/dev/null 2>&1 &
PF=$!; trap 'kill $PF' EXIT; sleep 2
if curl -fsS localhost:18081/healthz >/dev/null; then green "/healthz answers"; else red "/healthz silent"; ok=1; fi
exit $ok
