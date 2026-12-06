#!/usr/bin/env bash
# make down: remove everything so nothing keeps costing money.
source "$(dirname "$0")/lib.sh"
PLATFORM="${PLATFORM:-kind}"
if [[ "$PLATFORM" == "kind" ]]; then
  kind delete cluster --name "$CLUSTER" && green "kind cluster deleted"
else
  orange "destroying the $PLATFORM dev cluster with Terraform"
  terraform -chdir="$ROOT/infra/envs/$PLATFORM-dev" destroy
fi
