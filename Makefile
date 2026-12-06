# NightWatch: one command for every job. Run `make help` to see them.
SHELL := /usr/bin/env bash
PLATFORM ?= kind
PY := python3

.PHONY: help up check test lint demo attack-shell attack-miner attack-injection attack-rbac attack-cve \
        watchtowers check-up check-secure cost deploy down dev-install

help: ## Show every command
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk -F':.*?## ' '{printf "  \033[33m%-18s\033[0m %s\n", $$1, $$2}'

dev-install: ## Install Python dev tools for agent and responder
	$(PY) -m pip install -e "agent[dev]" -e "responder[dev]"

up: ## Build the castle on your laptop: kind + images + secrets + NightWatch (one command)
	./scripts/kind-up.sh
	./scripts/build-images.sh
	./scripts/secrets-dev.sh
	./scripts/install.sh

watchtowers: ## Add Trivy Operator, Kyverno and the castle rules
	./scripts/watchtowers.sh

test: ## Unit tests for agent and responder
	cd agent && $(PY) -m pytest -q
	cd responder && $(PY) -m pytest -q

lint: ## Lint, format check and type check
	cd agent && ruff check . && ruff format --check . && mypy nightwatch
	cd responder && ruff check . && ruff format --check . && mypy nightwatch_responder

check: lint test ## Everything CI checks locally (3 green checks: lint, types, tests)
	@printf '\033[32m✓ lint  ✓ types  ✓ tests\033[0m\n'

check-up: ## Stays up: pods healthy, /healthz answers
	./scripts/check-up.sh

check-secure: ## Stays secure: the brain cannot write, nothing runs as root
	./scripts/check-secure.sh

cost: ## Stays affordable: requests, AI usage, cost model
	./scripts/cost.sh

demo: ## Reset to a clean castle before recording (one-take rule)
	./scripts/demo-reset.sh

attack-shell: ## Safe demo: open a shell in a pod
	./scripts/attack-shell.sh

attack-miner: ## Safe demo: a fake crypto miner (auto quarantine)
	./scripts/attack-miner.sh

attack-injection: ## Safe demo: hidden orders in a command line
	./scripts/attack-injection.sh

attack-rbac: ## Safe demo: someone grants cluster-admin
	./scripts/attack-rbac.sh

attack-cve: ## Safe demo: a critical CVE (rings the bell for a rollback)
	./scripts/attack-cve.sh

deploy: ## Install on a cloud cluster: make deploy PLATFORM=eks|gke|aks|openshift
	PLATFORM=$(PLATFORM) ./scripts/install.sh

down: ## Tear it all down so nothing keeps costing money
	PLATFORM=$(PLATFORM) ./scripts/down.sh
