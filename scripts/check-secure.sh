#!/usr/bin/env bash
# Stays secure: the brain cannot write, and nothing runs as root.
source "$(dirname "$0")/lib.sh"
ok=0
SA="system:serviceaccount:$NS:nightwatch-agent"
for pair in "delete pods" "patch pods" "create clusterrolebindings" "get secrets"; do
  read -r verb resource <<< "$pair"
  if kubectl auth can-i "$verb" "$resource" --as "$SA" -A >/dev/null 2>&1; then
    red "agent can $pair (should not)"; ok=1
  else
    green "agent cannot $pair"
  fi
done
root=$(kubectl -n "$NS" get pods -l app.kubernetes.io/part-of=nightwatch \
  -o jsonpath='{range .items[*]}{.spec.securityContext.runAsNonRoot}{"\n"}{end}' | grep -vc true || true)
if [[ "$root" == "0" ]]; then
  green "all NightWatch pods run as non-root"
else
  red "$root pod(s) may run as root"; ok=1
fi
exit $ok
