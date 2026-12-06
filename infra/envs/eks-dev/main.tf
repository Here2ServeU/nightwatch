# Dev EKS castle. Remote state in S3 with locking; fill backend.hcl from backend.hcl.example.
terraform {
  backend "s3" {}
}

provider "aws" {
  region = var.region
  default_tags { tags = { project = "nightwatch", env = "dev", cost-center = "nightwatch" } }
}

variable "region" {
  type    = string
  default = "us-east-1"
}

module "cluster" {
  source = "../../modules/eks"
  name   = "nightwatch-dev"
  region = var.region
  tags   = { env = "dev" }
}

output "kubeconfig_command" { value = module.cluster.kubeconfig_command }
