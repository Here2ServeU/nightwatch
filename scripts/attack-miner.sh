#!/usr/bin/env bash
# DEMO (safe): a pod runs a harmless process NAMED like a crypto miner.
# Nothing is mined; Falco's NightWatch rule fires on the process name.
source "$(dirname "$0")/lib.sh"
kubectl create namespace playground --dry-run=client -o yaml | kubectl apply -f - >/dev/null
kubectl -n playground delete pod cpu-burner --ignore-not-found >/dev/null
kubectl -n playground run cpu-burner --image=busybox:1.36 --restart=Never \
  --overrides='{"spec":{"containers":[{"name":"miner","image":"busybox:1.36","command":["sh","-c","cp /bin/sleep /tmp/xmrig && /tmp/xmrig 3600"],"resources":{"limits":{"cpu":"50m","memory":"32Mi"}}}]}}'
green "fake miner started: expect an automatic quarantine within seconds"
