# Dev GKE castle. Remote state in a GCS bucket; fill backend.hcl from backend.hcl.example.
terraform {
  backend "gcs" {}
}

variable "project_id" { type = string }
variable "region" {
  type    = string
  default = "us-central1"
}

provider "google" {
  project = var.project_id
  region  = var.region
}

module "cluster" {
  source     = "../../modules/gke"
  name       = "nightwatch-dev"
  project_id = var.project_id
  region     = var.region
  labels     = { env = "dev" }
}

output "kubeconfig_command" { value = module.cluster.kubeconfig_command }
