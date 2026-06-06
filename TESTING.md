# Testing & Examples

## Quick Testing Guide

This guide provides commands to test each component of the Multi-Cloud Cost Optimization Dashboard.

---

## 1. Testing Service Startup

### Start Services

```bash
cd d:\Shwan\1\multi-cloud-cost-dashboard
docker-compose up -d
```

### Verify All Services Are Running

```bash
# Check container status
docker-compose ps

# Expected output:
# NAME                              STATUS
# multi-cloud-cost-exporter         Up X seconds (healthy)
# multi-cloud-prometheus            Up X seconds
# multi-cloud-grafana               Up X seconds
# multi-cloud-alertmanager          Up X seconds
```

---

## 2. Testing Cost Exporter (Port 8000)

### Health Check

```bash
# PowerShell
Invoke-WebRequest http://localhost:8000/health | ConvertFrom-Json

# Expected response:
# {
#   "status": "healthy",
#   "collector_status": "ready"
# }
```

### View Raw Metrics

```bash
# PowerShell
$response = Invoke-WebRequest http://localhost:8000/metrics
$response.Content | Select-String "cloud_"

# Expected output:
# cloud_costs_usd{cloud="aws",service="EC2",location="us-east-1"} 45.67
# cloud_costs_usd{cloud="azure",service="VirtualMachines",location="eastus"} 32.14
# total_cloud_costs_usd 123.45
```

### Index Page

```bash
# View exporter index
Invoke-WebRequest http://localhost:8000/ | Select-Object -ExpandProperty Content
```

---

## 3. Testing Prometheus (Port 9090)

### Access Prometheus UI

```
http://localhost:9090
```

### Query: Get All Metrics

In Prometheus UI → Expression field:

```promql
cloud_costs_usd
```

### Query: Total Cost

```promql
total_cloud_costs_usd
```

### Query: AWS Costs Only

```promql
cloud_total_costs_usd{cloud="aws"}
```

### Query: Top 5 Expensive Services

```promql
topk(5, cloud_costs_usd)
```

### Check Scrape Targets

```bash
# PowerShell
$targets = Invoke-RestMethod http://localhost:9090/api/v1/targets
$targets.data.activeTargets | Format-Table job, state, lastScrapeTime
```

### View Alerts

```bash
# PowerShell
$alerts = Invoke-RestMethod http://localhost:9090/api/v1/alerts
$alerts.data.alerts | Select-Object state, labels
```

---

## 4. Testing Grafana (Port 3000)

### Access Grafana

```
http://localhost:3000
```

**Credentials:**
- Username: `admin`
- Password: (check .env GRAFANA_ADMIN_PASSWORD or default: `admin`)

### Verify Dashboard

1. Go to "Dashboards" (left menu)
2. Click "Multi-Cloud Cost Optimization Dashboard"
3. Verify 9 panels load correctly:
   - Daily Costs (time series)
   - Cost Distribution (pie chart)
   - Total Daily Cost (stat)
   - AWS Daily Cost (stat)
   - Azure Daily Cost (stat)
   - GCP Daily Cost (stat)
   - Cost by Service (stacked bars)
   - Cost by Region (stacked bars)

### Test Data Source Connection

1. Go to "Configuration" → "Data Sources"
2. Click "Prometheus"
3. Click "Test" button
4. Should show "Data source is working"

---

## 5. Testing AlertManager (Port 9093)

### Access AlertManager UI

```
http://localhost:9093
```

### View Alert Routes

```bash
# PowerShell
$config = Invoke-RestMethod http://localhost:9093/api/v1/status
$config.data.config.route
```

### View Alerts

```bash
# PowerShell
$alerts = Invoke-RestMethod http://localhost:9093/api/v1/alerts
$alerts | Select-Object labels, status | Format-Table -AutoSize
```

---

## 6. Container Logs Testing

### View Exporter Logs

```bash
docker-compose logs -f multi-cloud-cost-exporter --tail 50
```

### View Prometheus Logs

```bash
docker-compose logs -f multi-cloud-prometheus --tail 50
```

### View Grafana Logs

```bash
docker-compose logs -f multi-cloud-grafana --tail 50
```

### View AlertManager Logs

```bash
docker-compose logs -f multi-cloud-alertmanager --tail 50
```

---

## 7. Testing Cost Collection (with Mock Data)

### Simulate Cost Data

When proper cloud credentials are not available, you can test the setup with mock data:

**Edit scripts/prometheus_exporter.py** to include mock metrics:

```python
def generate_prometheus_metrics(self) -> str:
    lines = []
    
    # Add mock data for testing
    mock_metrics = {
        'aws_EC2_us-east-1': 45.67,
        'aws_RDS_us-east-1': 28.34,
        'aws_S3_us-west-2': 12.15,
        'azure_VirtualMachines_eastus': 32.14,
        'azure_Storage_westus': 18.92,
        'gcp_compute.googleapis.com_us-central1': 28.92,
        'gcp_storage.googleapis.com_us-central1': 15.43,
    }
    
    lines.append("# HELP cloud_costs_usd Daily costs in USD")
    lines.append("# TYPE cloud_costs_usd gauge")
    
    for metric_key, cost in mock_metrics.items():
        parts = metric_key.split('_', 2)
        cloud = parts[0]
        service = parts[1]
        location = parts[2]
        
        labels = f'cloud="{cloud}",service="{service}",location="{location}"'
        lines.append(f"cloud_costs_usd{{{labels}}} {float(cost):.4f}")
    
    # ... rest of metrics
```

Then rebuild and restart:

```bash
docker-compose up -d --build
```

---

## 8. Testing Prometheus Queries

### Expression Examples

```promql
# Sum all costs
sum(cloud_costs_usd)

# Average cost per service
avg(cloud_costs_usd) by (service)

# Costs grouped by cloud
sum(cloud_costs_usd) by (cloud)

# Rate of change (cost per hour)
rate(cloud_costs_usd[1h])

# Compare AWS to others
cloud_total_costs_usd{cloud="aws"} / on() sum(cloud_total_costs_usd)

# Find services over budget ($50)
cloud_costs_usd > 50
```

### Test Alert Rules

```promql
# Test AWS budget alert expression
cloud_total_costs_usd{cloud="aws"} > 100

# Test multi-cloud alert
total_cloud_costs_usd > 300

# Test spike detection
rate(cloud_costs_usd[1h]) > 1.5 * avg_over_time(cloud_costs_usd[7d])
```

---

## 9. Integration Testing

### Complete Workflow Test

```bash
# 1. Verify all services running
docker-compose ps

# 2. Check exporter metrics
curl http://localhost:8000/metrics | grep -E "^cloud_"

# 3. Query Prometheus
$metric = Invoke-RestMethod 'http://localhost:9090/api/v1/query?query=total_cloud_costs_usd'
Write-Host "Total Cost: $($metric.data.result[0].value[1])"

# 4. Check Grafana dashboard
Start-Process "http://localhost:3000"

# 5. Verify Prometheus alerts
$alerts = Invoke-RestMethod 'http://localhost:9090/api/v1/alerts'
Write-Host "Alert Count: $($alerts.data.alerts.Count)"

# 6. View AlertManager status
$amstatus = Invoke-RestMethod 'http://localhost:9093/api/v1/status'
Write-Host "AlertManager Status: OK"
```

---

## 10. Performance Testing

### Metrics Volume

```bash
# Count available metrics
curl http://localhost:8000/metrics | grep "^cloud_" | wc -l

# Expected: 100-300 metrics depending on cloud usage
```

### Query Response Time

```bash
# Test Prometheus query performance
Measure-Command {
    Invoke-RestMethod 'http://localhost:9090/api/v1/query?query=sum(cloud_costs_usd)'
}

# Expected: < 100ms
```

### Data Retention

```bash
# Check Prometheus storage size
docker exec multi-cloud-prometheus du -sh /prometheus/

# Expected: 100MB - 1GB depending on retention and metrics volume
```

---

## 11. Troubleshooting Tests

### Test Port Connectivity

```bash
# Check if ports are accessible
Test-NetConnection localhost -Port 8000
Test-NetConnection localhost -Port 9090
Test-NetConnection localhost -Port 3000
Test-NetConnection localhost -Port 9093
```

### Test Docker Network

```bash
# Check container network
docker network inspect multi-cloud-cost-dashboard_monitoring

# Verify all containers connected
docker exec multi-cloud-prometheus ping cost-exporter
```

### Test Volume Persistence

```bash
# Check volumes
docker volume ls | grep multi-cloud

# Inspect volume
docker volume inspect multi-cloud-cost-dashboard_prometheus-data
```

---

## 12. Cleanup Testing Environment

```bash
# Stop all services
docker-compose down

# Remove volumes (WARNING: deletes data)
docker-compose down -v

# Remove images
docker rmi prom/prometheus grafana/grafana prom/alertmanager

# Full cleanup
docker-compose down --remove-orphans -v
```

---

## Sample Test Output

### Successful Service Status

```
NAME                              COMMAND             STATUS
multi-cloud-cost-exporter         python prometheus   Up 2 minutes (healthy)
multi-cloud-prometheus            /bin/prometheus     Up 2 minutes
multi-cloud-grafana               /run.sh             Up 2 minutes
multi-cloud-alertmanager          /bin/alertmanager   Up 2 minutes
```

### Successful Metrics Output

```
# HELP cloud_costs_usd Daily costs in USD by cloud provider and service
# TYPE cloud_costs_usd gauge
cloud_costs_usd{cloud="aws",service="EC2",location="us-east-1"} 45.6700
cloud_costs_usd{cloud="aws",service="RDS",location="us-east-1"} 28.3400
cloud_costs_usd{cloud="azure",service="VirtualMachines",location="eastus"} 32.1400
cloud_costs_usd{cloud="gcp",service="compute.googleapis.com",location="us-central1"} 28.9200

# HELP total_cloud_costs_usd Total cost across all clouds
# TYPE total_cloud_costs_usd gauge
total_cloud_costs_usd 135.0900

# HELP cloud_total_costs_usd Total cost by cloud provider
# TYPE cloud_total_costs_usd gauge
cloud_total_costs_usd{cloud="aws"} 74.0100
cloud_total_costs_usd{cloud="azure"} 32.1400
cloud_total_costs_usd{cloud="gcp"} 28.9200
```

---

## Next: Manual Testing Checklist

- [ ] All services start successfully
- [ ] Health check endpoint responds
- [ ] Prometheus scrapes exporter metrics
- [ ] Grafana dashboard loads
- [ ] Dashboard panels show data
- [ ] AlertManager receives alerts
- [ ] Alerts fire based on thresholds
- [ ] Data persists across container restarts
- [ ] Logs are available and informative

---

**Test Status**: ✅ Complete Testing Guide
**Version**: 1.0
**Last Updated**: June 2024
