output "instance_name" {
  description = "Name of the Compute Instance"
  value       = google_compute_instance.cost_monitoring_instance.name
}

output "instance_self_link" {
  description = "Self link of the instance"
  value       = google_compute_instance.cost_monitoring_instance.self_link
}

output "instance_public_ip" {
  description = "Public IP of the instance"
  value       = google_compute_instance.cost_monitoring_instance.network_interface[0].access_config[0].nat_ip
}

output "gcs_bucket_name" {
  description = "Name of the GCS bucket"
  value       = google_storage_bucket.cost_data.name
}

output "bigquery_dataset_id" {
  description = "ID of the BigQuery dataset"
  value       = google_bigquery_dataset.cost_dataset.dataset_id
}
