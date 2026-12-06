#!/usr/bin/env bash
# make demo: reset the playground so every recording starts from the same clean state.
source "$(dirname "$0")/lib.sh"
kubectl delete namespace playground --ignore-not-found --wait=true >/dev/null
kubectl -n "$NS" delete nightwatchactions --all >/dev/null 2>&1 || true
kubectl -n "$NS" rollout restart deploy/nightwatch-agent >/dev/null
kubectl -n "$NS" rollout status deploy/nightwatch-agent --timeout=120s >/dev/null
green "clean castle: ready to record"
