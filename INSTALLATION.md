# Multi-Cloud Cost Optimization Dashboard - Complete Setup Guide

## 📋 Table of Contents

1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Installation](#installation)
4. [Configuration](#configuration)
5. [Deployment](#deployment)
6. [Usage](#usage)
7. [Troubleshooting](#troubleshooting)
8. [Advanced Configuration](#advanced-configuration)

---

## Overview

This project provides a complete solution for monitoring and optimizing cloud costs across AWS, Azure, and GCP using:

- **Terraform** for infrastructure provisioning
- **Python** for multi-cloud cost collection
- **Prometheus** for metrics collection and alerting
- **Grafana** for visualization
- **Docker** for containerization and easy deployment

### Architecture Components

```
Cloud APIs (AWS, Azure, GCP)
          ↓
   Python Cost Collector
          ↓
Prometheus Exporter (http://localhost:8000)
          ↓
    Prometheus Server
          ↓
    Grafana Dashboard
          ↓
    AlertManager
```

---

## Prerequisites

### System Requirements

- **Docker & Docker Compose**: Latest version
- **Terraform**: 1.0 or higher (for cloud deployment)
- **Python**: 3.11+ (if running without Docker)
- **Disk Space**: 5GB minimum
- **Network**: Access to cloud provider APIs

### Cloud Provider Accounts & Credentials

#### AWS
- AWS Account with credentials configured
- IAM user with permissions:
  - `ce:GetCostAndUsage` (Cost Explorer)
  - `sts:GetCallerIdentity` (Account ID)
  - `s3:*` (for data storage)

#### Azure
- Azure Subscription
- Service Principal credentials:
  - Tenant ID
  - Client ID
  - Client Secret
- Cost Management Reader role

#### GCP
- GCP Project
- Service Account with permissions:
  - `bigquery.datasets.get`
  - `bigquery.tables.get`
  - `billing.accounts.get`

---

## Installation

### Step 1: Clone/Download Project

```bash
# Navigate to your projects directory
cd d:\Shwan\1

# The project is already created at:
# d:\Shwan\1\multi-cloud-cost-dashboard
cd multi-cloud-cost-dashboard
```

### Step 2: Install Docker & Docker Compose

```powershell
# On Windows, install Docker Desktop which includes Docker Compose
# Download from: https://www.docker.com/products/docker-desktop

# Verify installation
docker --version
docker-compose --version
```

### Step 3: Verify Project Structure

```powershell
# Verify all files are present
ls -Recurse -Name -File

# Key files to check:
# - docker-compose.yml
# - .env.example
# - terraform/ (aws, azure, gcp subdirectories)
# - scripts/ (cost_collector.py, prometheus_exporter.py)
# - prometheus/ (prometheus.yml, alert_rules.yml)
# - grafana/ (dashboards, provisioning)
```

---

## Configuration

### Step 1: Create Environment File

```powershell
# Copy example environment file
Copy-Item .env.example .env

# Edit the .env file with your credentials
notepad .env
```

### Step 2: Configure AWS Credentials

```env
AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
AWS_DEFAULT_REGION=us-east-1
```

**Getting AWS Credentials:**
1. Login to AWS Console
2. Go to IAM → Users
3. Select your user → Security credentials
4. Create Access Key
5. Copy Access Key ID and Secret Access Key

### Step 3: Configure Azure Credentials

```env
AZURE_TENANT_ID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
AZURE_CLIENT_ID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
AZURE_CLIENT_SECRET=your_client_secret_value
AZURE_SUBSCRIPTION_ID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
```

**Getting Azure Credentials:**
1. Login to Azure Portal
2. Go to Azure AD → App registrations
3. Create new app registration
4. Copy Application (client) ID and Tenant ID
5. Create client secret under Certificates & secrets
6. Go to Subscriptions and copy Subscription ID

### Step 4: Configure GCP Credentials

```env
GCP_PROJECT_ID=my-gcp-project-123
GOOGLE_APPLICATION_CREDENTIALS=/path/to/gcp-key.json
```

**Getting GCP Credentials:**
1. Go to Google Cloud Console
2. Create a Service Account
3. Create a Service Account Key (JSON)
4. Download the JSON key file
5. Place it in your project directory or specify the path

### Step 5: Configure Grafana

```env
GRAFANA_ADMIN_USER=admin
GRAFANA_ADMIN_PASSWORD=your_secure_password
```

### Step 6: Configure Slack Notifications (Optional)

```env
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL
```

**Getting Slack Webhook:**
1. Go to Slack workspace settings
2. Create Incoming Webhook
3. Select channel for notifications
4. Copy Webhook URL

---

## Deployment

### Step 1: Start All Services

```powershell
# Navigate to project directory
cd d:\Shwan\1\multi-cloud-cost-dashboard

# Pull latest images and start services
docker-compose up -d

# View logs
docker-compose logs -f

# Check service status
docker-compose ps
```

### Step 2: Verify Services Are Running

```powershell
# Check cost exporter
curl http://localhost:8000/health
# Expected response: {"status": "healthy", "collector_status": "ready"}

# Check Prometheus
curl http://localhost:9090
# Should return Prometheus UI

# Check Grafana
curl http://localhost:3000
# Should return Grafana UI
```

### Step 3: Access Web Interfaces

1. **Grafana** (Visualization): http://localhost:3000
   - Username: admin
   - Password: (from .env GRAFANA_ADMIN_PASSWORD)

2. **Prometheus** (Metrics): http://localhost:9090
   - No authentication required

3. **AlertManager** (Alerts): http://localhost:9093
   - No authentication required

4. **Cost Exporter** (Raw Metrics): http://localhost:8000/metrics
   - Raw Prometheus metrics

---

## Usage

### Viewing Cost Data in Grafana

1. **Login to Grafana**
   ```
   URL: http://localhost:3000
   Username: admin
   Password: (from .env)
   ```

2. **Access Dashboard**
   - Click "Dashboards" in left menu
   - Select "Multi-Cloud Cost Optimization Dashboard"

3. **View Metrics**
   - **Daily Costs**: Time series showing cost trends
   - **Cost Distribution**: Pie chart by cloud provider
   - **Cloud Totals**: Individual cards for AWS, Azure, GCP
   - **Service Breakdown**: Costs by service
   - **Region Breakdown**: Costs by region

4. **Set Time Range**
   - Use date picker in top right
   - Customize time range for analysis

### Querying Prometheus Directly

```bash
# View available metrics
curl http://localhost:9090/api/v1/query?query=cloud_costs_usd

# Get total cost
curl http://localhost:9090/api/v1/query?query=total_cloud_costs_usd

# Get AWS costs only
curl http://localhost:9090/api/v1/query?query='cloud_total_costs_usd{cloud="aws"}'
```

### Monitoring Alerts

1. **Prometheus Alerts**
   - Go to http://localhost:9090/alerts
   - View firing and pending alerts

2. **AlertManager**
   - Go to http://localhost:9093
   - View alert routing and history

3. **Slack Notifications** (if configured)
   - Receive alerts in configured Slack channel
   - Critical alerts in #critical-alerts
   - Warnings in #cost-warnings

---

## Troubleshooting

### Services Won't Start

```powershell
# Check if ports are in use
Get-NetTCPConnection -LocalPort 8000,9090,3000,9093

# Stop and remove containers
docker-compose down -v

# Rebuild and start
docker-compose up -d --build
```

### No Cost Data Appearing

```powershell
# Check exporter logs
docker logs multi-cloud-cost-exporter

# Verify credentials in .env file
cat .env

# Test cloud provider connectivity
# AWS test
aws sts get-caller-identity --region us-east-1

# Azure test
az account show

# GCP test
gcloud projects describe $GCP_PROJECT_ID
```

### Prometheus Not Scraping Metrics

```powershell
# Check if exporter is running
curl http://localhost:8000/health

# Verify Prometheus config
docker exec multi-cloud-prometheus cat /etc/prometheus/prometheus.yml

# Check Prometheus targets
curl http://localhost:9090/api/v1/targets
```

### Grafana No Data

```powershell
# Verify Prometheus data source in Grafana
# Go to Configuration → Data Sources → Prometheus
# Click "Test" button

# Check if data exists in Prometheus
curl http://localhost:9090/api/v1/query?query=total_cloud_costs_usd
```

### Container Logs

```powershell
# View all logs
docker-compose logs

# Follow logs in real-time
docker-compose logs -f

# Logs for specific service
docker logs multi-cloud-prometheus
docker logs multi-cloud-grafana
docker logs multi-cloud-cost-exporter
```

---

## Advanced Configuration

### Customizing Alert Thresholds

Edit `prometheus/alert_rules.yml`:

```yaml
# Find this section and modify thresholds
- alert: AWSCostOverBudget
  expr: cloud_total_costs_usd{cloud="aws"} > 100  # Change 100 to your threshold
  for: 5m
```

### Changing Collection Frequency

Edit `scripts/cost_collector.py`:

```python
# Modify the scheduler in start_scheduler() function
schedule.every().day.at("00:05").do(scheduled_collection)  # Daily at 00:05 UTC
schedule.every(6).hours.do(scheduled_collection)  # Every 6 hours
```

### Adding Custom Metrics

1. Modify `cost_collector.py` to add metrics
2. Update `prometheus_exporter.py` to expose them
3. Rebuild Docker image: `docker-compose up -d --build`

### Scaling for Production

1. **Use Managed Services:**
   - AWS: Use CloudWatch for metrics
   - Azure: Use Azure Monitor
   - GCP: Use Cloud Monitoring

2. **Deploy on Kubernetes:**
   - Convert docker-compose to Helm charts
   - Use Prometheus Operator
   - Implement HA setup

3. **Enable High Availability:**
   - Deploy multiple Prometheus instances
   - Use external storage (S3, Azure Blob, GCS)
   - Configure remote storage for long-term retention

### Integrating with Existing Monitoring

```yaml
# Add to existing Prometheus scrape config
global:
  scrape_interval: 15s

scrape_configs:
  # Your existing configs...
  
  # Add cost exporter
  - job_name: 'multi-cloud-costs'
    static_configs:
      - targets: ['your-exporter-host:8000']
```

---

## Terraform Deployment

### AWS Infrastructure

```powershell
cd terraform\aws

# Initialize
terraform init

# Review plan
terraform plan -var-file="terraform.tfvars"

# Apply
terraform apply -var-file="terraform.tfvars"

# Get outputs
terraform output

# Cleanup when done
terraform destroy -var-file="terraform.tfvars"
```

### Azure Infrastructure

```powershell
cd terraform\azure

# Initialize
terraform init

# Review plan
terraform plan -var-file="terraform.tfvars"

# Apply
terraform apply -var-file="terraform.tfvars"

# Get outputs
terraform output

# Cleanup
terraform destroy -var-file="terraform.tfvars"
```

### GCP Infrastructure

```powershell
cd terraform\gcp

# Initialize
terraform init

# Review plan
terraform plan -var-file="terraform.tfvars"

# Apply
terraform apply -var-file="terraform.tfvars"

# Get outputs
terraform output

# Cleanup
terraform destroy -var-file="terraform.tfvars"
```

---

## Performance Tuning

### Reduce Metric Cardinality

Edit `scripts/prometheus_exporter.py` to filter metrics:

```python
# Only export top services
if cost_value > MIN_COST_THRESHOLD:
    # export metric
```

### Adjust Scrape Intervals

In `prometheus/prometheus.yml`:

```yaml
global:
  scrape_interval: 30s  # Increase for lower load
  evaluation_interval: 30s
```

### Optimize Storage

```yaml
# In docker-compose.yml, set retention
command:
  - '--storage.tsdb.retention.time=7d'  # Keep 7 days instead of 15
```

---

## Backup & Recovery

### Backup Prometheus Data

```powershell
# Create backup
docker-compose exec prometheus tar -czf /prometheus/backup.tar.gz /prometheus/data

# Extract backup
docker exec -it multi-cloud-prometheus tar -xzf /prometheus/backup.tar.gz -C /
```

### Backup Grafana Data

```powershell
# Backup Grafana database
docker-compose exec grafana grafana-cli admin export-dashboard
```

---

## Support & Documentation

### Key Documentation Files

- `README.md` - Main project documentation
- `terraform/README.md` - Terraform deployment guide
- `prometheus/README.md` - Prometheus configuration
- `grafana/README.md` - Grafana dashboard guide
- `QUICKSTART.md` - Quick reference guide

### Useful Commands

```powershell
# Check service health
docker-compose ps
docker-compose logs

# Restart services
docker-compose restart

# Remove and rebuild
docker-compose down -v
docker-compose up -d --build

# View specific logs
docker logs -f multi-cloud-cost-exporter
docker logs -f multi-cloud-prometheus
docker logs -f multi-cloud-grafana
```

---

## Next Steps

1. ✅ Configure cloud credentials in `.env`
2. ✅ Start services with `docker-compose up -d`
3. ✅ Access Grafana at http://localhost:3000
4. ✅ Review and customize alert thresholds
5. ✅ Deploy infrastructure with Terraform
6. ✅ Configure Slack notifications in AlertManager
7. ✅ Set up backup strategy for data persistence

---

**Last Updated**: June 2024
**Version**: 1.0
**Status**: Production Ready ✅
