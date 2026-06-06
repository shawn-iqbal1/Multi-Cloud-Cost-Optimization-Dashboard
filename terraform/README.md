# Terraform Configuration

## Provisioning Infrastructure

This directory contains Terraform modules for provisioning identical infrastructure on each cloud provider.

### Directory Structure

```
terraform/
├── aws/
│   ├── main.tf              # AWS resources
│   ├── variables.tf         # Input variables
│   ├── outputs.tf           # Output values
│   └── terraform.tfvars.example
├── azure/
│   ├── main.tf              # Azure resources
│   ├── variables.tf         # Input variables
│   ├── outputs.tf           # Output values
│   └── terraform.tfvars.example
├── gcp/
│   ├── main.tf              # GCP resources
│   ├── variables.tf         # Input variables
│   ├── outputs.tf           # Output values
│   └── terraform.tfvars.example
└── README.md
```

## AWS Deployment

### Prerequisites

```bash
# Install AWS CLI and configure credentials
aws configure

# Install Terraform
terraform --version  # Requires 1.0+
```

### Deploy

```bash
cd terraform/aws

# Initialize Terraform
terraform init

# Review changes
terraform plan -var-file="terraform.tfvars"

# Apply configuration
terraform apply -var-file="terraform.tfvars"
```

### Resources Provisioned

- **EC2 Instance**: t2.micro Ubuntu 20.04 instance
- **S3 Bucket**: Cost data storage
- **Security Group**: Allow all inbound/outbound traffic
- **IAM**: Permissions for cost access

### Cleanup

```bash
terraform destroy -var-file="terraform.tfvars"
```

## Azure Deployment

### Prerequisites

```bash
# Install Azure CLI and login
az login

# Install Terraform
terraform --version  # Requires 1.0+
```

### Deploy

```bash
cd terraform/azure

# Initialize Terraform
terraform init

# Review changes
terraform plan -var-file="terraform.tfvars"

# Apply configuration
terraform apply -var-file="terraform.tfvars"
```

### Resources Provisioned

- **Resource Group**: Logical container for resources
- **Virtual Network**: VNet with subnet
- **Virtual Machine**: Standard_B1s Ubuntu 20.04 instance
- **Public IP**: Static IP for VM access
- **Storage Account**: Cost data storage
- **Network Interfaces & Security Groups**: Networking setup

### Cleanup

```bash
terraform destroy -var-file="terraform.tfvars"
```

## GCP Deployment

### Prerequisites

```bash
# Install Google Cloud SDK and login
gcloud auth login
gcloud config set project YOUR_PROJECT_ID

# Install Terraform
terraform --version  # Requires 1.0+
```

### Deploy

```bash
cd terraform/gcp

# Initialize Terraform
terraform init

# Review changes
terraform plan -var-file="terraform.tfvars"

# Apply configuration
terraform apply -var-file="terraform.tfvars"
```

### Resources Provisioned

- **Compute Instance**: e2-micro instance with Debian 11
- **VPC Network**: Custom network with subnet
- **Firewall Rules**: Allow traffic to cost dashboard
- **GCS Bucket**: Cost data storage
- **BigQuery Dataset**: Cost analysis dataset
- **BigQuery Table**: Cost metrics storage

### Cleanup

```bash
terraform destroy -var-file="terraform.tfvars"
```

## Configuration

### AWS Configuration (terraform.tfvars)

```hcl
aws_region    = "us-east-1"
environment   = "dev"
instance_type = "t2.micro"
```

### Azure Configuration (terraform.tfvars)

```hcl
subscription_id = "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
location        = "East US"
environment     = "dev"
vm_size         = "Standard_B1s"
```

### GCP Configuration (terraform.tfvars)

```hcl
project_id   = "your-gcp-project-id"
region       = "us-central1"
zone         = "us-central1-a"
environment  = "dev"
machine_type = "e2-micro"
```

## Outputs

Each module outputs resource IDs and connection details:

### AWS Outputs

```
instance_id = "i-0123456789abcdef0"
instance_public_ip = "54.123.45.67"
s3_bucket_name = "cost-dashboard-123456789-dev"
```

### Azure Outputs

```
resource_group_name = "rg-cost-dashboard-dev"
vm_id = "/subscriptions/xxx/resourceGroups/rg-cost-dashboard-dev/providers/Microsoft.Compute/virtualMachines/vm-cost-dev"
vm_public_ip = "20.123.45.67"
storage_account_name = "costdatadevabc12345"
```

### GCP Outputs

```
instance_name = "cost-monitoring-dev"
instance_public_ip = "35.123.45.67"
gcs_bucket_name = "your-project-cost-data-dev-abc12345"
bigquery_dataset_id = "cost_dashboard_dev"
```

## State Management

Terraform state files are stored locally by default. For production:

```bash
# Configure remote state (S3 example)
terraform {
  backend "s3" {
    bucket         = "terraform-state"
    key            = "multi-cloud-dashboard"
    region         = "us-east-1"
    encrypt        = true
    dynamodb_table = "terraform-locks"
  }
}
```

## Best Practices

1. **Version Control**: Never commit `.tfstate` files
2. **Environment Separation**: Use separate folders or workspaces
3. **Sensitive Values**: Use environment variables for secrets
4. **Planning**: Always run `terraform plan` before `apply`
5. **Cleanup**: Run `terraform destroy` when infrastructure is no longer needed
6. **Tags**: Use tags consistently across resources for cost tracking
7. **Documentation**: Update this file when modifying modules

## Common Issues

### AWS: Insufficient IAM permissions
- Ensure your AWS user has EC2, S3, and IAM permissions

### Azure: Authentication failed
- Run `az login` and verify subscription ID in terraform.tfvars

### GCP: Service account not found
- Ensure service account key is downloaded and path is correct

## Cost Considerations

| Cloud | Resource | Est. Monthly Cost |
|-------|----------|-------------------|
| AWS | t2.micro EC2 + S3 | $5-10 |
| Azure | Standard_B1s VM + Storage | $10-15 |
| GCP | e2-micro Compute + Storage + BigQuery | $5-10 |
| **Total** | | **$20-35** |

These are test configurations with minimal resources.

---

For Terraform documentation, visit: https://www.terraform.io/docs
