# AKS cluster for NightWatch: Azure CNI + network policy, OIDC + Workload Identity, small pool.
terraform {
  required_version = ">= 1.6"
  required_providers {
    azurerm = { source = "hashicorp/azurerm", version = "~> 4.14" }
  }
}

variable "name" { type = string }
variable "location" { type = string }
variable "node_size" {
  type    = string
  default = "Standard_B2s"
}
variable "node_count" {
  type    = number
  default = 2
}
variable "tags" {
  type    = map(string)
  default = {}
}

locals {
  tags = merge({ project = "nightwatch", cost-center = "nightwatch", managed-by = "terraform" }, var.tags)
}

resource "azurerm_resource_group" "this" {
  name     = "${var.name}-rg"
  location = var.location
  tags     = local.tags
}

resource "azurerm_log_analytics_workspace" "this" {
  name                = "${var.name}-logs"
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  sku                 = "PerGB2018"
  retention_in_days   = 30
  tags                = local.tags
}

resource "azurerm_kubernetes_cluster" "this" {
  name                      = var.name
  location                  = azurerm_resource_group.this.location
  resource_group_name       = azurerm_resource_group.this.name
  dns_prefix                = var.name
  oidc_issuer_enabled       = true
  workload_identity_enabled = true
  local_account_disabled    = false # set true once Entra ID admin groups are wired
  sku_tier                  = "Free"

  default_node_pool {
    name                        = "watch"
    vm_size                     = var.node_size
    node_count                  = var.node_count
    os_disk_size_gb             = 64
    temporary_name_for_rotation = "watchtmp"
    upgrade_settings { max_surge = "10%" }
  }

  identity { type = "SystemAssigned" }

  network_profile {
    network_plugin = "azure"
    network_policy = "azure"
  }

  oms_agent {
    log_analytics_workspace_id = azurerm_log_analytics_workspace.this.id
  }

  tags = local.tags
}

resource "azurerm_monitor_diagnostic_setting" "audit" {
  name                       = "${var.name}-audit"
  target_resource_id         = azurerm_kubernetes_cluster.this.id
  log_analytics_workspace_id = azurerm_log_analytics_workspace.this.id
  enabled_log { category = "kube-audit-admin" }
}

output "cluster_name" { value = azurerm_kubernetes_cluster.this.name }
output "kubeconfig_command" {
  value = "az aks get-credentials --resource-group ${azurerm_resource_group.this.name} --name ${var.name}"
}
