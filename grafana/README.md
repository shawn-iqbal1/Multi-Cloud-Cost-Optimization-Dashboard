# Grafana Configuration

## Overview
This directory contains Grafana dashboard provisioning configuration.

## Files
- `datasources/prometheus-datasource.json` - Prometheus data source configuration
- `dashboards/cost-dashboard.json` - Multi-cloud cost dashboard

## Dashboard Overview

### Dashboard: Multi-Cloud Cost Optimization Dashboard

The dashboard includes the following visualizations:

1. **Daily Costs by Cloud Provider and Service** (Time Series)
   - Shows cost trends for each cloud provider and service

2. **Cost Distribution by Cloud** (Pie Chart)
   - Visual breakdown of costs between AWS, Azure, and GCP

3. **Total Daily Cost** (Stat)
   - Current day total cost across all clouds
   - Color-coded: Green (<$100), Yellow ($100-$300), Red (>$300)

4. **AWS Daily Cost** (Stat)
   - Total daily cost for AWS

5. **Azure Daily Cost** (Stat)
   - Total daily cost for Azure

6. **GCP Daily Cost** (Stat)
   - Total daily cost for GCP

7. **Cost per Service by Cloud** (Time Series)
   - Stacked bar chart showing cost breakdown by service

8. **Cost per Region by Cloud** (Time Series)
   - Stacked bar chart showing cost breakdown by region

## Adding to Grafana

The dashboard is automatically provisioned through docker-compose. To manually import:

1. Access Grafana UI at `http://localhost:3000`
2. Go to Dashboards → Import
3. Upload or copy the JSON from `cost-dashboard.json`
4. Select Prometheus as the data source
5. Save the dashboard

## Customization

To customize the dashboard:
- Edit `cost-dashboard.json` directly
- Modify queries in the "targets" section
- Adjust thresholds and color schemes in "fieldConfig"
- Change refresh rate in "refresh" field
