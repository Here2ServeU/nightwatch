#!/usr/bin/env bash
# Shared helpers for NightWatch scripts.
set -euo pipefail
NS="${NIGHTWATCH_NS:-nightwatch}"
CLUSTER="${NIGHTWATCH_KIND_CLUSTER:-nightwatch}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
green() { printf '\033[32m✓ %s\033[0m\n' "$*"; }
orange() { printf '\033[33m→ %s\033[0m\n' "$*"; }
red() { printf '\033[31m▲ %s\033[0m\n' "$*"; }
export NS CLUSTER ROOT
need() { command -v "$1" >/dev/null 2>&1 || { red "missing tool: $1 (see docs/lessons/m01-l01.md)"; exit 1; }; }
