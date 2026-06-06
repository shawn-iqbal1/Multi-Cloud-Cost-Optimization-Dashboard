# Prometheus Configuration

## Overview
This directory contains Prometheus configuration for monitoring multi-cloud costs.

## Files
- `prometheus.yml` - Main Prometheus configuration
- `alert_rules.yml` - Alert rules for cost anomalies and budget overruns

## Configuration Details

### Scrape Jobs
- **prometheus**: Prometheus self-monitoring
- **cost-exporter**: Cost collector exporter endpoint (port 8000)

### Alert Rules
1. **Per-Cloud Budget Alerts**: Warns when individual cloud costs exceed $100/day
2. **Multi-Cloud Budget Alert**: Critical alert when total costs exceed $300/day
3. **Cost Spike Detection**: Identifies unusual cost spikes (150% above baseline)
4. **Exporter Health**: Monitors if the cost exporter is available
5. **High Service Costs**: Informational alerts for services costing >$50/day

## Customization
To adjust alert thresholds, edit the `expr` field in `alert_rules.yml`:
- Change `100` for per-cloud thresholds
- Change `300` for total multi-cloud threshold
- Adjust `1.5` for spike sensitivity (higher = less sensitive)
