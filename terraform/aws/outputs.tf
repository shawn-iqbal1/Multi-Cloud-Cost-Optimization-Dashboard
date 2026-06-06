output "instance_id" {
  description = "ID of the EC2 instance"
  value       = aws_instance.cost_monitoring_instance.id
}

output "instance_public_ip" {
  description = "Public IP of the EC2 instance"
  value       = aws_instance.cost_monitoring_instance.public_ip
}

output "s3_bucket_name" {
  description = "Name of the S3 bucket for cost data"
  value       = aws_s3_bucket.cost_data.id
}

output "s3_bucket_arn" {
  description = "ARN of the S3 bucket"
  value       = aws_s3_bucket.cost_data.arn
}
