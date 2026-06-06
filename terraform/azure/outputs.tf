output "resource_group_name" {
  description = "Name of the resource group"
  value       = azurerm_resource_group.cost_dashboard.name
}

output "vm_id" {
  description = "ID of the Virtual Machine"
  value       = azurerm_virtual_machine.cost_vm.id
}

output "vm_public_ip" {
  description = "Public IP of the Virtual Machine"
  value       = azurerm_public_ip.cost_pip.ip_address
}

output "storage_account_name" {
  description = "Name of the storage account"
  value       = azurerm_storage_account.cost_storage.name
}

output "storage_account_id" {
  description = "ID of the storage account"
  value       = azurerm_storage_account.cost_storage.id
}
