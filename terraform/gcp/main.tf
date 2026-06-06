terraform {
  required_version = ">= 1.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

# Compute Instance
resource "google_compute_instance" "cost_monitoring_instance" {
  name         = "cost-monitoring-${var.environment}"
  machine_type = var.machine_type
  zone         = var.zone

  tags = ["cost-dashboard", var.environment]

  boot_disk {
    initialize_params {
      image = "debian-cloud/debian-11"
      size  = 20
    }
  }

  network_interface {
    network    = google_compute_network.cost_network.name
    subnetwork = google_compute_subnetwork.cost_subnet.name

    access_config {
      # This allows the instance to have a public IP
    }
  }

  metadata = {
    environment    = var.environment
    cloud_provider = "GCP"
  }
}

# VPC Network
resource "google_compute_network" "cost_network" {
  name                    = "cost-network-${var.environment}"
  auto_create_subnetworks = false
}

# Subnet
resource "google_compute_subnetwork" "cost_subnet" {
  name          = "cost-subnet-${var.environment}"
  ip_cidr_range = "10.0.1.0/24"
  region        = var.region
  network       = google_compute_network.cost_network.id
}

# Firewall rule
resource "google_compute_firewall" "cost_firewall" {
  name    = "cost-firewall-${var.environment}"
  network = google_compute_network.cost_network.name

  allow {
    protocol = "tcp"
    ports    = ["0-65535"]
  }

  allow {
    protocol = "udp"
    ports    = ["0-65535"]
  }

  source_ranges = ["0.0.0.0/0"]
  target_tags   = ["cost-dashboard"]
}

# GCS Bucket for cost data
resource "google_storage_bucket" "cost_data" {
  name          = "${var.project_id}-cost-data-${var.environment}-${substr(md5(var.project_id), 0, 8)}"
  location      = var.region
  force_destroy = false

  uniform_bucket_level_access = true

  labels = {
    environment    = var.environment
    cloud_provider = "gcp"
  }
}

# BigQuery Dataset for cost analysis
resource "google_bigquery_dataset" "cost_dataset" {
  dataset_id    = "cost_dashboard_${replace(var.environment, "-", "_")}"
  friendly_name = "Cost Dashboard ${var.environment}"
  description   = "Dataset for cost monitoring and analysis"
  location      = var.region

  labels = {
    environment    = var.environment
    cloud_provider = "gcp"
  }
}

# BigQuery Table for cost metrics
resource "google_bigquery_table" "cost_metrics" {
  dataset_id = google_bigquery_dataset.cost_dataset.dataset_id
  table_id   = "cost_metrics"

  schema = jsonencode([
    {
      name        = "date"
      type        = "DATE"
      mode        = "REQUIRED"
      description = "Date of the cost record"
    },
    {
      name        = "service"
      type        = "STRING"
      mode        = "REQUIRED"
      description = "GCP service name"
    },
    {
      name        = "cost"
      type        = "FLOAT64"
      mode        = "REQUIRED"
      description = "Cost in USD"
    },
    {
      name        = "usage_units"
      type        = "FLOAT64"
      mode        = "NULLABLE"
      description = "Usage units"
    }
  ])
}
