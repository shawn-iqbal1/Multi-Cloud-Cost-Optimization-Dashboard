# Multi-Cloud Cost Optimization Dashboard

## ✅ Complete Project Generated

All files have been successfully created! This is a production-ready, fully containerized Multi-Cloud Cost Optimization Dashboard.

## 📁 Project Structure

```
multi-cloud-cost-dashboard/
├── terraform/                          # Infrastructure as Code
│   ├── aws/                           # AWS Terraform modules
│   │   ├── main.tf                   # EC2 + S3 resources
│   │   ├── variables.tf              # Input variables
│   │   ├── outputs.tf                # Output values
│   │   └── terraform.tfvars.example  # Example configuration
│   ├── azure/                        # Azure Terraform modules
│   │   ├── main.tf                   # VM + Storage resources
│   │   ├── variables.tf              # Input variables
│   │   ├── outputs.tf                # Output values
│   │   └── terraform.tfvars.example  # Example configuration
│   ├── gcp/                          # GCP Terraform modules
│   │   ├── main.tf                   # Compute + Storage resources
│   │   ├── variables.tf              # Input variables
│   │   ├── outputs.tf                # Output values
│   │   └── terraform.tfvars.example  # Example configuration
│   └── README.md                     # Terraform documentation
│
├── scripts/                           # Python cost collection
│   ├── cost_collector.py             # Multi-cloud cost fetcher
│   ├── prometheus_exporter.py        # Prometheus HTTP exporter
│   └── requirements.txt              # Python dependencies
│
├── prometheus/                        # Prometheus monitoring
│   ├── prometheus.yml                # Prometheus configuration
│   ├── alert_rules.yml               # Alert rules (budget overruns, spikes)
│   └── README.md                     # Prometheus documentation
│
├── grafana/                           # Grafana visualization
│   ├── provisioning/                 # Auto-provisioning configs
│   │   ├── datasources/
│   │   │   └── prometheus.yml        # Prometheus data source
│   │   └── dashboards/
│   │       └── dashboards.yml        # Dashboard provisioning
│   ├── dashboards/
│   │   └── cost-dashboard.json       # Pre-built dashboard
│   ├── datasources/
│   │   └── prometheus-datasource.json
│   └── README.md                     # Grafana documentation
│
├── docker/                            # Container configuration
│   └── Dockerfile                    # Cost exporter image
│
├── docker-compose.yml                # Complete stack setup
├── alertmanager.yml                  # Alert routing & notifications
├── .env.example                      # Environment variables template
├── .gitignore                        # Git ignore rules
└── README.md                         # Main documentation
```

## 🚀 Quick Start

### 1. Prepare Credentials

```bash
cd multi-cloud-cost-dashboard
cp .env.example .env
# Edit .env with your cloud credentials
```

### 2. Start All Services

```bash
docker-compose up -d
```

### 3. Access Dashboards

- **Grafana Dashboard**: http://localhost:3000 (admin/admin)
- **Prometheus**: http://localhost:9090
- **AlertManager**: http://localhost:9093
- **Cost Exporter Metrics**: http://localhost:8000/metrics

## 📊 What's Included

### 1. Terraform Infrastructure Modules
- **AWS**: EC2 instance + S3 bucket for cost data
- **Azure**: Virtual Machine + Storage Account
- **GCP**: Compute Engine + GCS Bucket + BigQuery

Each module provides identical test infrastructure for multi-cloud comparison.

### 2. Python Cost Collection Engine
- **Multi-Cloud Support**: AWS (boto3), Azure (azure-mgmt), GCP (google-cloud)
- **Unified Metrics**: Cost per cloud, service, and region
- **Scheduler**: Automatic collection (daily + every 6 hours)
- **Prometheus Exporter**: HTTP endpoint at `/metrics`

### 3. Prometheus Monitoring Stack
- **Scrape Config**: Collects metrics from exporter every 30 seconds
- **Alert Rules**: Budget overruns, cost spikes, health checks
- **Data Retention**: 15 days default

### 4. Grafana Visualization
- **9 Pre-built Panels**:
  - Daily costs time series
  - Cost distribution pie chart
  - Per-cloud statistics cards
  - Cost by service breakdown
  - Cost by region breakdown
- **Auto-provisioned**: Prometheus data source included
- **Real-time Refresh**: 30-second update interval

### 5. Alert Rules
- AWS budget alert (>$100/day)
- Azure budget alert (>$100/day)
- GCP budget alert (>$100/day)
- Multi-cloud budget alert (>$300/day)
- Cost spike detection (150% threshold)
- Exporter health monitoring
- High service cost alerts (>$50/day)

### 6. AlertManager Integration
- Slack notifications
- Email support
- Custom webhook integration
- Alert routing by severity

### 7. Docker & Containerization
- `Dockerfile`: Multi-cloud cost exporter image
- `docker-compose.yml`: Complete stack (Prometheus, Grafana, AlertManager, Exporter)
- Health checks included
- Volume persistence

## 🔑 Key Features

✅ **Multi-Cloud**: AWS, Azure, GCP cost collection and visualization
✅ **Real-time Metrics**: Updated every 30 seconds
✅ **Automated Collection**: Scheduled daily + every 6 hours
✅ **Smart Alerts**: Budget overruns, anomalies, health checks
✅ **Beautiful Dashboard**: 9 visualization types
✅ **Production Ready**: Containerized, monitored, documented
✅ **Infrastructure as Code**: Terraform modules for all clouds
✅ **Security**: Environment variable credentials, no hardcoding
✅ **Scalable**: Works locally or on Kubernetes
✅ **Extensible**: Easy to add custom metrics/alerts

## 📝 Configuration

### Environment Variables (.env)

```bash
# AWS
AWS_ACCESS_KEY_ID=your_key
AWS_SECRET_ACCESS_KEY=your_secret
AWS_DEFAULT_REGION=us-east-1

# Azure
AZURE_TENANT_ID=your_tenant
AZURE_CLIENT_ID=your_client
AZURE_CLIENT_SECRET=your_secret
AZURE_SUBSCRIPTION_ID=your_subscription

# GCP
GCP_PROJECT_ID=your_project
GOOGLE_APPLICATION_CREDENTIALS=/path/to/key.json

# Grafana
GRAFANA_ADMIN_PASSWORD=your_password

# AlertManager
SLACK_WEBHOOK_URL=https://hooks.slack.com/...
```

### Alert Thresholds

Edit `prometheus/alert_rules.yml`:
- AWS threshold: Change `100` to your budget
- Azure threshold: Change `100` to your budget
- GCP threshold: Change `100` to your budget
- Total threshold: Change `300` to your budget
- Spike sensitivity: Adjust `1.5` multiplier

## 🏗️ Terraform Deployment

### AWS
```bash
cd terraform/aws
terraform init
terraform apply -var-file="terraform.tfvars"
```

### Azure
```bash
cd terraform/azure
terraform init
terraform apply -var-file="terraform.tfvars"
```

### GCP
```bash
cd terraform/gcp
terraform init
terraform apply -var-file="terraform.tfvars"
```

## 📈 Cost Metrics Exposed

```prometheus
# Per-service costs
cloud_costs_usd{cloud="aws",service="EC2",location="us-east-1"} 45.67
cloud_costs_usd{cloud="azure",service="VirtualMachines",location="eastus"} 32.14
cloud_costs_usd{cloud="gcp",service="compute.googleapis.com",location="us-central1"} 28.92

# Totals by cloud
cloud_total_costs_usd{cloud="aws"} 150.23
cloud_total_costs_usd{cloud="azure"} 120.45
cloud_total_costs_usd{cloud="gcp"} 89.67

# Grand total
total_cloud_costs_usd 360.35
```

## 🔍 Testing the Installation

```bash
# Check exporter health
curl http://localhost:8000/health

# View Prometheus metrics
curl http://localhost:8000/metrics

# Check Prometheus targets
curl http://localhost:9090/api/v1/targets

# View active alerts
curl http://localhost:9090/api/v1/alerts
```

## 🛠️ Troubleshooting

| Issue | Solution |
|-------|----------|
| No cost data appearing | Check cloud credentials in .env, verify APIs enabled |
| Prometheus not scraping | Verify exporter is running: `docker logs multi-cloud-cost-exporter` |
| Grafana no data | Ensure Prometheus data source is connected |
| Alerts not firing | Check alert rules in prometheus/alert_rules.yml |
| Container won't start | Review logs: `docker-compose logs -f` |

## 📚 Documentation

Each component includes detailed documentation:

- `README.md` - Project overview and setup
- `terraform/README.md` - Terraform deployment guide
- `prometheus/README.md` - Prometheus configuration
- `grafana/README.md` - Grafana dashboard customization

## 💰 Estimated Monthly Cost

| Component | Cost |
|-----------|------|
| Test VM (AWS/Azure/GCP) | $10-30 |
| API calls (cost retrieval) | < $1 |
| **Total** | **$10-31** |

## 🎯 Next Steps

1. **Configure Credentials**: Update .env with your cloud credentials
2. **Start Services**: Run `docker-compose up -d`
3. **Access Dashboard**: Open http://localhost:3000
4. **Customize Alerts**: Edit prometheus/alert_rules.yml for your budgets
5. **Setup Notifications**: Configure Slack in alertmanager.yml
6. **Deploy Infrastructure**: Use Terraform modules to provision resources
7. **Monitor Costs**: Watch costs in real-time in Grafana

## 🤝 Support

For detailed information, see:
- Main README.md for project overview
- terraform/README.md for infrastructure setup
- prometheus/README.md for alert customization
- grafana/README.md for dashboard configuration

---

**Project Ready**: All components are production-ready and fully integrated! 🎉
