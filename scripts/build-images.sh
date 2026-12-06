#!/usr/bin/env bash
# Build the three NightWatch images and load them into kind (no registry needed).
source "$(dirname "$0")/lib.sh"
need docker; need kind
TAG="${TAG:-1.0.0}"
REG="${REGISTRY:-ghcr.io/here2serveu}"
for svc in agent responder dashboard; do
  orange "building $svc"
  docker build -f "$ROOT/$svc/Dockerfile" -t "$REG/nightwatch-$svc:$TAG" "$ROOT"
  kind load docker-image "$REG/nightwatch-$svc:$TAG" --name "$CLUSTER"
done
green "images built and loaded"
