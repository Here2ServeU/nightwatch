#!/usr/bin/env bash
# DEMO (safe): open a shell inside a running pod. Falco sees it; NightWatch explains it.
source "$(dirname "$0")/lib.sh"
kubectl create namespace playground --dry-run=client -o yaml | kubectl apply -f - >/dev/null
kubectl -n playground run web --image=nginx:1.27-alpine --restart=Never \
  --overrides='{"spec":{"containers":[{"name":"web","image":"nginx:1.27-alpine","resources":{"limits":{"cpu":"100m","memory":"64Mi"}}}]}}' \
  >/dev/null 2>&1 || true
kubectl -n playground wait --for=condition=Ready pod/web --timeout=90s >/dev/null
orange "opening a shell in playground/web"
kubectl -n playground exec web -- sh -c 'id; cat /etc/hostname' || true
green "done: watch the agent log or the dashboard"
