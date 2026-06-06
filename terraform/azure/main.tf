terraform {
  required_version = ">= 1.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.0"
    }
  }
}

provider "azurerm" {
  features {}
  
  subscription_id = var.subscription_id
}

# Resource Group
resource "azurerm_resource_group" "cost_dashboard" {
  name     = "rg-cost-dashboard-${var.environment}"
  location = var.location
  
  tags = {
    Environment = var.environment
    CloudProvider = "Azure"
  }
}

# Virtual Network
resource "azurerm_virtual_network" "cost_vnet" {
  name                = "vnet-cost-${var.environment}"
  address_space       = ["10.0.0.0/16"]
  location            = azurerm_resource_group.cost_dashboard.location
  resource_group_name = azurerm_resource_group.cost_dashboard.name
}

# Subnet
resource "azurerm_subnet" "cost_subnet" {
  name                 = "subnet-cost-${var.environment}"
  resource_group_name  = azurerm_resource_group.cost_dashboard.name
  virtual_network_name = azurerm_virtual_network.cost_vnet.name
  address_prefixes     = ["10.0.1.0/24"]
}

# Network Interface
resource "azurerm_network_interface" "cost_nic" {
  name                = "nic-cost-${var.environment}"
  location            = azurerm_resource_group.cost_dashboard.location
  resource_group_name = azurerm_resource_group.cost_dashboard.name

  ip_configuration {
    name                          = "testconfiguration1"
    subnet_id                     = azurerm_subnet.cost_subnet.id
    private_ip_address_allocation = "Dynamic"
    public_ip_address_id          = azurerm_public_ip.cost_pip.id
  }
}

# Public IP
resource "azurerm_public_ip" "cost_pip" {
  name                = "pip-cost-${var.environment}"
  location            = azurerm_resource_group.cost_dashboard.location
  resource_group_name = azurerm_resource_group.cost_dashboard.name
  allocation_method   = "Static"
}

# Network Security Group
resource "azurerm_network_security_group" "cost_nsg" {
  name                = "nsg-cost-${var.environment}"
  location            = azurerm_resource_group.cost_dashboard.location
  resource_group_name = azurerm_resource_group.cost_dashboard.name

  security_rule {
    name                       = "AllowAllInbound"
    priority                   = 100
    direction                  = "Inbound"
    access                     = "Allow"
    protocol                   = "*"
    source_port_range          = "*"
    destination_port_range     = "*"
    source_address_prefix      = "*"
    destination_address_prefix = "*"
  }

  security_rule {
    name                       = "AllowAllOutbound"
    priority                   = 100
    direction                  = "Outbound"
    access                     = "Allow"
    protocol                   = "*"
    source_port_range          = "*"
    destination_port_range     = "*"
    source_address_prefix      = "*"
    destination_address_prefix = "*"
  }
}

# Azure Virtual Machine
resource "azurerm_virtual_machine" "cost_vm" {
  name                  = "vm-cost-${var.environment}"
  location              = azurerm_resource_group.cost_dashboard.location
  resource_group_name   = azurerm_resource_group.cost_dashboard.name
  network_interface_ids = [azurerm_network_interface.cost_nic.id]
  vm_size               = var.vm_size

  delete_os_disk_on_delete    = true
  delete_data_disks_on_delete = true

  os_profile {
    computer_name  = "cost-vm"
    admin_username = "azureuser"
  }

  os_profile_linux_config {
    disable_password_authentication = false
  }

  storage_image_reference {
    publisher = "Canonical"
    offer     = "0001-com-ubuntu-server-focal"
    sku       = "20_04-lts-gen2"
    version   = "latest"
  }

  storage_os_disk {
    name              = "disk-cost-${var.environment}"
    caching           = "ReadWrite"
    create_option     = "FromImage"
    managed_disk_type = "Premium_LRS"
  }

  tags = {
    Environment = var.environment
    CloudProvider = "Azure"
  }
}

# Storage Account for cost data
resource "azurerm_storage_account" "cost_storage" {
  name                     = "costdata${replace(var.environment, "-", "")}${substr(md5(azurerm_resource_group.cost_dashboard.id), 0, 8)}"
  resource_group_name      = azurerm_resource_group.cost_dashboard.name
  location                 = azurerm_resource_group.cost_dashboard.location
  account_tier             = "Standard"
  account_replication_type = "LRS"

  tags = {
    Environment = var.environment
    CloudProvider = "Azure"
  }
}

# Storage Container
resource "azurerm_storage_container" "cost_data_container" {
  name                  = "cost-data"
  storage_account_name  = azurerm_storage_account.cost_storage.name
  container_access_type = "private"
}
