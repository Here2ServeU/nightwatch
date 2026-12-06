# Runbook: install on EKS, GKE or AKS

1. Remote state: copy `infra/envs/<cloud>-dev/backend.hcl.example` to `backend.hcl` and fill it in.
2. `terraform -chdir=infra/envs/<cloud>-dev init -backend-config=backend.hcl`
3. `terraform -chdir=infra/envs/<cloud>-dev apply`, then run the printed kubeconfig command.
4. Managed PostgreSQL: create it with the pgvector extension and put its URL in the `nightwatch-secrets` secret under `database-url` (use External Secrets in production).
5. `make deploy PLATFORM=eks` (or gke, aks).
6. Audit logs: EKS sends them to CloudWatch, GKE to Cloud Logging, AKS to Log Analytics (all enabled by the Terraform modules). Forward them to `POST /api/ingest/audit` with your log shipper, or use Falco's k8saudit plugins for each cloud.
7. When finished: `PLATFORM=eks make down`.
