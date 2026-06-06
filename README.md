# Multi-Cloud Cost Optimization Dashboard

A comprehensive solution for monitoring and optimizing costs across AWS, Azure, and GCP cloud providers.

## Project Overview

This project provides:

- **Multi-Cloud Cost Collection**: Automated daily cost collection from AWS, Azure, and GCP
- **Prometheus Exporter**: Custom exporter exposing cost metrics in Prometheus format
- **Real-time Monitoring**: Prometheus scrapes metrics every 30 seconds
- **Rich Dashboards**: Grafana dashboards with cost breakdowns by cloud, service, and region
- **Intelligent Alerts**: Prometheus alerts for budget overruns and cost anomalies
- **Infrastructure as Code**: Terraform modules to provision identical test infrastructure
- **Containerized**: Docker and docker-compose for easy local deployment

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Cloud Providers                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐           │
│  │     AWS      │  │    Azure     │  │     GCP      │           │
│  │  (boto3)     │  │  (azure-mgmt)│  │  (cloud API) │           │
│  └──────────────┘  └──────────────┘  └──────────────┘           │
└─────────────────────────────────────────────────────────────────┘
              ↓              ↓              ↓
┌─────────────────────────────────────────────────────────────────┐
│              Cost Collector (Python)                            │
│  - Fetches daily costs and usage data                           │
│  - Aggregates metrics by cloud/service/region                  │
│  - Runs on schedule (daily + every 6 hours)                    │
└─────────────────────────────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────────────────────────────┐
│         Prometheus Exporter (HTTP:8000)                         │
│  - Exposes metrics at /metrics endpoint                         │
│  - Prometheus format output                                     │
│  - Health check at /health                                      │
└─────────────────────────────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────────────────────────────┐
│            Prometheus (HTTP:9090)                               │
│  - Scrapes exporter every 30 seconds                            │
│  - Evaluates alert rules                                        │
│  - 15-day data retention (default)                              │
└─────────────────────────────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────────────────────────────┐
│              Grafana (HTTP:3000)                                │
│  - Multi-Cloud Cost Dashboard                                   │
│  - Cost trends, distributions, breakdowns                       │
│  - Real-time visualization                                      │
└─────────────────────────────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────────────────────────────┐
│           AlertManager (HTTP:9093)                              │
│  - Receives alerts from Prometheus                              │
│  - Routes and notifies (email, Slack, webhook)                  │
└─────────────────────────────────────────────────────────────────┘
```

## Prerequisites

- Docker and Docker Compose
- Terraform 1.0+
- Python 3.11+
- Cloud provider credentials:
  - **AWS**: Access Key ID and Secret Access Key
  - **Azure**: Tenant ID, Client ID, Client Secret, Subscription ID
  - **GCP**: Service Account JSON key file and Project ID

## Quick Start

### 1. Clone and Setup

```bash
cd multi-cloud-cost-dashboard
cp .env.example .env
```

### 2. Configure Credentials

Edit `.env` with your cloud provider credentials:

```bash
# AWS
AWS_ACCESS_KEY_ID=your_key
AWS_SECRET_ACCESS_KEY=your_secret

# Azure
AZURE_TENANT_ID=your_tenant
AZURE_CLIENT_ID=your_client
AZURE_CLIENT_SECRET=your_secret
AZURE_SUBSCRIPTION_ID=your_subscription

# GCP
GCP_PROJECT_ID=your_project
GOOGLE_APPLICATION_CREDENTIALS=/path/to/gcp-key.json
```

### 3. Start Services

```bash
docker-compose up -d
```

This starts:
- Cost Exporter (Port 8000)
- Prometheus (Port 9090)
- Grafana (Port 3000)
- AlertManager (Port 9093)

### 4. Access Dashboards

- **Grafana**: http://localhost:3000 (admin/admin)
- **Prometheus**: http://localhost:9090
- **AlertManager**: http://localhost:9093
- **Exporter Metrics**: http://localhost:8000/metrics

## Terraform Deployment

Deploy infrastructure on each cloud provider:

### AWS

```bash
cd terraform/aws
terraform init
terraform plan
terraform apply -var-file="terraform.tfvars"
```

### Azure

```bash
cd terraform/azure
terraform init
terraform plan
terraform apply -var-file="terraform.tfvars"
```

### GCP

```bash
cd terraform/gcp
terraform init
terraform plan
terraform apply -var-file="terraform.tfvars"
```

## Cost Collector Details

### Python Scripts

- **cost_collector.py**: Multi-cloud cost collection logic
  - `AWSCostCollector`: Queries AWS Cost Explorer API
  - `AzureCostCollector`: Queries Azure Cost Management API
  - `GCPCostCollector`: Queries GCP BigQuery billing export
  - `CostCollector`: Unified interface for all clouds

- **prometheus_exporter.py**: HTTP exporter for Prometheus
  - Exposes `/metrics` endpoint
  - Exposes `/health` endpoint
  - Runs scheduler for periodic collection

- **requirements.txt**: Python dependencies

### Metrics Exposed

```prometheus
# Per-service costs
cloud_costs_usd{cloud="aws",service="EC2",location="us-east-1"} 45.67
cloud_costs_usd{cloud="azure",service="VirtualMachines",location="eastus"} 32.14
cloud_costs_usd{cloud="gcp",service="compute.googleapis.com",location="us-central1"} 28.92

# Total by cloud
cloud_total_costs_usd{cloud="aws"} 150.23
cloud_total_costs_usd{cloud="azure"} 120.45
cloud_total_costs_usd{cloud="gcp"} 89.67

# Grand total
total_cloud_costs_usd 360.35
```

## Prometheus Alerts

Alert rules are defined in `prometheus/alert_rules.yml`:

1. **AWSCostOverBudget**: AWS daily cost > $100
2. **AzureCostOverBudget**: Azure daily cost > $100
3. **GCPCostOverBudget**: GCP daily cost > $100
4. **TotalMultiCloudCostOverBudget**: Total daily cost > $300
5. **CostSpikeDetected**: 150% increase from 7-day average
6. **CostExporterDown**: Exporter service unavailable
7. **HighServiceCost**: Individual service cost > $50

### Customize Thresholds

Edit `prometheus/alert_rules.yml`:

```yaml
# Change AWS threshold from $100 to $200
- alert: AWSCostOverBudget
  expr: cloud_total_costs_usd{cloud="aws"} > 200  # Edit this value
```

## Grafana Dashboard

The default dashboard includes:

1. **Daily Costs Time Series**: Cost trends over time
2. **Cost Distribution Pie**: Breakdown by cloud provider
3. **Per-Cloud Statistics**: Individual cloud cost cards
4. **Cost by Service**: Stacked bar chart by service
5. **Cost by Region**: Stacked bar chart by region

### Import Custom Dashboard

1. Navigate to Grafana UI
2. Click "+" → Dashboard → Import
3. Upload `grafana/dashboards/cost-dashboard.json`
4. Select Prometheus data source
5. Save

## Configuration Files

### prometheus.yml
- Scrape interval: 15s
- Evaluation interval: 15s
- Scrape targets:
  - Prometheus self (port 9090)
  - Cost exporter (port 8000)

### alert_rules.yml
- Budget overrun alerts (per-cloud and total)
- Cost spike detection
- Exporter health monitoring

### docker-compose.yml
- Containerized services
- Volume management
- Network isolation
- Health checks

## Docker Images

- **prom/prometheus**: Official Prometheus image
- **grafana/grafana**: Official Grafana image
- **prom/alertmanager**: Official AlertManager image
- **python:3.11-slim**: Custom exporter image

## Environment Variables

```bash
# AWS
AWS_ACCESS_KEY_ID
AWS_SECRET_ACCESS_KEY
AWS_DEFAULT_REGION

# Azure
AZURE_TENANT_ID
AZURE_CLIENT_ID
AZURE_CLIENT_SECRET
AZURE_SUBSCRIPTION_ID

# GCP
GCP_PROJECT_ID
GOOGLE_APPLICATION_CREDENTIALS

# Grafana
GRAFANA_ADMIN_USER
GRAFANA_ADMIN_PASSWORD

# Exporter
EXPORTER_HOST
EXPORTER_PORT
```

## Troubleshooting

### Cost data not appearing

1. Check exporter logs: `docker logs multi-cloud-cost-exporter`
2. Verify credentials in `.env`
3. Check cloud provider APIs are enabled
4. Test exporter: `curl http://localhost:8000/metrics`

### Prometheus not scraping

1. Check Prometheus logs: `docker logs multi-cloud-prometheus`
2. Verify exporter is running: `curl http://localhost:8000/health`
3. Check prometheus.yml configuration

### Grafana not showing data

1. Verify Prometheus data source is configured
2. Check dashboard queries in Grafana UI
3. Manually run PromQL queries in Prometheus

## Performance Optimization

- Adjust scrape intervals in `prometheus.yml`
- Configure metric retention in docker-compose
- Filter metrics in exporter to reduce cardinality
- Use recording rules for complex queries

## Security Considerations

1. **Credentials**: Use environment variables, not hardcoded
2. **Network**: Run behind reverse proxy in production
3. **Alerts**: Configure AlertManager for secure notifications
4. **RBAC**: Implement Grafana user roles and permissions
5. **Backups**: Regularly backup Prometheus and Grafana data volumes

## Scaling

For production deployments:

1. Use managed Prometheus/Grafana services
2. Implement HA setup with multiple instances
3. Use external object storage for metrics
4. Deploy on Kubernetes for auto-scaling
5. Configure log aggregation

## Cost Estimation

Monthly cost for this setup (approximate):

| Component | Cost |
|-----------|------|
| Cloud VM (test infrastructure) | $10-30 |
| API calls for cost retrieval | < $1 |
| Total | $10-31 |

## Support

For issues or questions:

1. Check logs: `docker-compose logs -f`
2. Review alert rules: `prometheus/alert_rules.yml`
3. Test metrics endpoint: `curl http://localhost:8000/metrics`
4. Verify cloud provider credentials

## License

This project is provided as-is for cost optimization purposes.

## Next Steps

1. **Customization**: Modify alert thresholds for your budgets
2. **Notifications**: Configure AlertManager for Slack/email alerts
3. **Production**: Deploy on Kubernetes or managed services
4. **Automation**: Integrate with GitLab/GitHub CI/CD
5. **Reporting**: Export data for BI tools

---

**Last Updated**: June 2024
**Version**: 1.0
# Multi-Cloud Cost Optimization Dashboard
