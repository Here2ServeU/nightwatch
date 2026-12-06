# License report (third-party components)

| Component | Use | License |
| --- | --- | --- |
| FastAPI, pydantic, httpx, uvicorn | agent | MIT / BSD-3-Clause |
| nats-py | agent | Apache-2.0 |
| psycopg | agent | LGPL-3.0 (used as a library, unmodified) |
| kubernetes (Python client) | agent, responder | Apache-2.0 |
| kopf | responder | MIT |
| prometheus-client, OpenTelemetry | agent | Apache-2.0 |
| Next.js, React | dashboard | MIT |
| Falco, Falcosidekick | watchtower (separate chart) | Apache-2.0 |
| NATS server | messenger road (separate chart) | Apache-2.0 |
| LiteLLM proxy | gateway (separate image) | MIT [VERIFY for the enterprise features you enable] |
| PostgreSQL, pgvector | ledger | PostgreSQL License |
| Trivy Operator, Kyverno | watchtowers (separate charts) | Apache-2.0 |

Generate the full transitive report from the release SBOMs before any sale.
