#!/usr/bin/env bash
# Put the night watch on duty: install or upgrade the Helm chart.
source "$(dirname "$0")/lib.sh"
need helm
PLATFORM="${PLATFORM:-kind}"
extra=()
[[ "$PLATFORM" != "kind" ]] && extra+=(-f "$ROOT/deploy/helm/nightwatch/values-$PLATFORM.yaml")
helm dependency build "$ROOT/deploy/helm/nightwatch" >/dev/null
read -r -a user_args <<< "${HELM_EXTRA:-}"
# ${arr[@]+...} keeps empty arrays safe on macOS bash 3.2 with set -u
helm upgrade --install nightwatch "$ROOT/deploy/helm/nightwatch" -n "$NS" --create-namespace \
  ${extra[@]+"${extra[@]}"} --set global.platform="$PLATFORM" \
  ${user_args[@]+"${user_args[@]}"} --wait --timeout 10m
green "NightWatch installed on $PLATFORM"
