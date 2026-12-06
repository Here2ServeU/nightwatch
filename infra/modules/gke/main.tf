# GKE cluster for NightWatch: Dataplane V2 (network policy), Workload Identity, small pool.
terraform {
  required_version = ">= 1.6"
  required_providers {
    google = { source = "hashicorp/google", version = "~> 6.14" }
  }
}

variable "name" { type = string }
variable "project_id" { type = string }
variable "region" { type = string }
variable "machine_type" {
  type    = string
  default = "e2-standard-2"
}
variable "node_count" {
  type    = number
  default = 1 # per zone in a regional cluster; keep 1 for dev
}
variable "labels" {
  type    = map(string)
  default = {}
}

locals {
  labels = merge({ project = "nightwatch", cost-center = "nightwatch", managed-by = "terraform" }, var.labels)
}

resource "google_container_cluster" "this" {
  name     = var.name
  project  = var.project_id
  location = var.region

  remove_default_node_pool = true
  initial_node_count       = 1
  deletion_protection      = false

  datapath_provider = "ADVANCED_DATAPATH" # Dataplane V2 enforces NetworkPolicy
  release_channel { channel = "REGULAR" }
  workload_identity_config { workload_pool = "${var.project_id}.svc.id.goog" }
  logging_config { enable_components = ["SYSTEM_COMPONENTS", "WORKLOADS", "APISERVER"] }
  resource_labels = local.labels
}

resource "google_container_node_pool" "watch" {
  name     = "watch"
  project  = var.project_id
  location = var.region
  cluster  = google_container_cluster.this.name

  node_count = var.node_count
  node_config {
    machine_type = var.machine_type
    disk_size_gb = 50
    oauth_scopes = ["https://www.googleapis.com/auth/cloud-platform"]
    workload_metadata_config { mode = "GKE_METADATA" }
    shielded_instance_config { enable_secure_boot = true }
    labels          = local.labels
    resource_labels = local.labels
  }
  management {
    auto_repair  = true
    auto_upgrade = true
  }
}

output "cluster_name" { value = google_container_cluster.this.name }
output "kubeconfig_command" {
  value = "gcloud container clusters get-credentials ${var.name} --region ${var.region} --project ${var.project_id}"
}
