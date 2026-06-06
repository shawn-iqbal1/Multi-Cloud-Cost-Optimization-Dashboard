terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# Create a simple EC2 instance for cost tracking
resource "aws_instance" "cost_monitoring_instance" {
  ami                    = data.aws_ami.ubuntu.id
  instance_type          = var.instance_type
  vpc_security_group_ids = [aws_security_group.allow_all.id]
  
  tags = {
    Name        = "cost-monitoring-${var.environment}"
    Environment = var.environment
    CloudProvider = "AWS"
  }
}

# Create an S3 bucket for cost data storage
resource "aws_s3_bucket" "cost_data" {
  bucket = "cost-dashboard-${data.aws_caller_identity.current.account_id}-${var.environment}"
  
  tags = {
    Name        = "cost-data-bucket"
    Environment = var.environment
    CloudProvider = "AWS"
  }
}

resource "aws_s3_bucket_versioning" "cost_data" {
  bucket = aws_s3_bucket.cost_data.id
  versioning_configuration {
    status = "Enabled"
  }
}

# Security group
resource "aws_security_group" "allow_all" {
  name        = "cost-monitoring-sg-${var.environment}"
  description = "Security group for cost monitoring"

  ingress {
    from_port   = 0
    to_port     = 65535
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Environment = var.environment
  }
}

# Data source for Ubuntu AMI
data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"] # Canonical

  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd/ubuntu-focal-20.04-amd64-server-*"]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }
}

# Data source for current AWS account ID
data "aws_caller_identity" "current" {}
