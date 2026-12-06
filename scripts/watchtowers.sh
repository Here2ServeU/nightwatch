#!/usr/bin/env bash
# More watchtowers: Trivy Operator (vulnerabilities) and Kyverno (castle rules).
source "$(dirname "$0")/lib.sh"
need helm; need kubectl
helm repo add aqua https://aquasecurity.github.io/helm-charts/ >/dev/null
helm repo add kyverno https://kyverno.github.io/kyverno/ >/dev/null
helm repo update >/dev/null
helm upgrade --install trivy-operator aqua/trivy-operator -n nightwatch-watchtowers \
  --create-namespace --version 0.25.0 --set trivy.ignoreUnfixed=true --wait
helm upgrade --install kyverno kyverno/kyverno -n nightwatch-watchtowers \
  --version 3.3.4 --wait
kubectl apply -f "$ROOT/policies/kyverno/"
green "watchtowers up: trivy-operator, kyverno, castle rules"
