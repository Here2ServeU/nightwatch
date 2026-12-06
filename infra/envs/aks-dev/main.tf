# Dev AKS castle. Remote state in Azure Storage; fill backend.hcl from backend.hcl.example.
terraform {
  backend "azurerm" {}
}

provider "azurerm" {
  features {}
}

variable "location" {
  type    = string
  default = "eastus"
}

module "cluster" {
  source   = "../../modules/aks"
  name     = "nightwatch-dev"
  location = var.location
  tags     = { env = "dev" }
}

output "kubeconfig_command" { value = module.cluster.kubeconfig_command }
