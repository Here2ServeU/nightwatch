#!/usr/bin/env bash
# Build the castle grounds: a 2-node kind cluster with NetworkPolicy support.
source "$(dirname "$0")/lib.sh"
need kind; need kubectl
if kind get clusters | grep -qx "$CLUSTER"; then
  green "kind cluster '$CLUSTER' already exists"
else
  orange "creating kind cluster '$CLUSTER'"
  kind create cluster --name "$CLUSTER" --config "$ROOT/scripts/kind-config.yaml"
fi
kubectl create namespace "$NS" --dry-run=client -o yaml | kubectl apply -f -
kubectl label namespace "$NS" pod-security.kubernetes.io/enforce=baseline --overwrite >/dev/null
green "castle grounds ready"
