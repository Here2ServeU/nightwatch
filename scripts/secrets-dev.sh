#!/usr/bin/env bash
# Create DEV secrets. Production uses External Secrets + your cloud's secret manager.
# Nothing here is written to disk or to Git.
source "$(dirname "$0")/lib.sh"
need kubectl; need openssl
if ! kubectl -n "$NS" get secret nightwatch-postgres >/dev/null 2>&1; then
  kubectl -n "$NS" create secret generic nightwatch-postgres \
    --from-literal=password="$(openssl rand -hex 24)"
fi
# Optional keys: export them before running to turn features on.
args=()
[[ -n "${SLACK_BOT_TOKEN:-}" ]] && args+=(--from-literal=slack-bot-token="$SLACK_BOT_TOKEN")
[[ -n "${SLACK_SIGNING_SECRET:-}" ]] && args+=(--from-literal=slack-signing-secret="$SLACK_SIGNING_SECRET")
kubectl -n "$NS" create secret generic nightwatch-secrets ${args[@]+"${args[@]}"} \
  --dry-run=client -o yaml | kubectl apply -f -
gw=()
[[ -n "${OPENAI_API_KEY:-}" ]] && gw+=(--from-literal=OPENAI_API_KEY="$OPENAI_API_KEY")
[[ -n "${AZURE_API_KEY:-}" ]] && gw+=(--from-literal=AZURE_API_KEY="$AZURE_API_KEY")
kubectl -n "$NS" create secret generic nightwatch-gateway ${gw[@]+"${gw[@]}"} \
  --dry-run=client -o yaml | kubectl apply -f -
green "dev secrets in place (no model key = rule-based triage only)"
