import os
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import boto3
from azure.identity import DefaultAzureCredential
from azure.mgmt.costmanagement import CostManagementClient
from google.cloud import billing_v1
import schedule
import time

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class AWSCostCollector:
    """Collect cost and usage data from AWS"""
    
    def __init__(self):
        self.ce_client = boto3.client('ce', region_name='us-east-1')
        self.sts_client = boto3.client('sts')
        self.account_id = self.sts_client.get_caller_identity()['Account']
        
    def get_daily_costs(self, days_back: int = 1) -> Dict[str, float]:
        """Fetch daily costs for AWS services"""
        try:
            end_date = datetime.utcnow().date()
            start_date = end_date - timedelta(days=days_back)
            
            response = self.ce_client.get_cost_and_usage(
                TimePeriod={
                    'Start': start_date.isoformat(),
                    'End': end_date.isoformat()
                },
                Granularity='DAILY',
                Metrics=['UnblendedCost'],
                GroupBy=[
                    {
                        'Type': 'DIMENSION',
                        'Key': 'SERVICE'
                    },
                    {
                        'Type': 'DIMENSION',
                        'Key': 'REGION'
                    }
                ]
            )
            
            costs = {}
            for result in response['ResultsByTime']:
                for group in result['Groups']:
                    service = group['Keys'][0]
                    region = group['Keys'][1]
                    cost = float(group['Metrics']['UnblendedCost']['Amount'])
                    
                    key = f"aws_{service}_{region}"
                    costs[key] = cost
            
            logger.info(f"Collected {len(costs)} AWS cost metrics")
            return costs
            
        except Exception as e:
            logger.error(f"Error collecting AWS costs: {e}")
            return {}


class AzureCostCollector:
    """Collect cost and usage data from Azure"""
    
    def __init__(self, subscription_id: str):
        self.subscription_id = subscription_id
        self.credential = DefaultAzureCredential()
        self.client = CostManagementClient(self.credential)
        
    def get_daily_costs(self, days_back: int = 1) -> Dict[str, float]:
        """Fetch daily costs for Azure services"""
        try:
            end_date = datetime.utcnow().date()
            start_date = end_date - timedelta(days=days_back)
            
            scope = f"subscriptions/{self.subscription_id}"
            
            query = {
                "type": "Usage",
                "timeframe": "Custom",
                "timePeriod": {
                    "from": f"{start_date.isoformat()}T00:00:00Z",
                    "to": f"{end_date.isoformat()}T23:59:59Z"
                },
                "dataset": {
                    "granularity": "Daily",
                    "aggregation": {
                        "totalCost": {
                            "name": "PreTaxCost",
                            "function": "Sum"
                        }
                    },
                    "grouping": [
                        {
                            "type": "Dimension",
                            "name": "ServiceName"
                        },
                        {
                            "type": "Dimension",
                            "name": "ResourceLocation"
                        }
                    ]
                }
            }
            
            response = self.client.query.usage(scope, query)
            
            costs = {}
            if response.rows:
                for row in response.rows:
                    service = row[0] if len(row) > 0 else "Unknown"
                    location = row[1] if len(row) > 1 else "Unknown"
                    cost = float(row[2]) if len(row) > 2 else 0.0
                    
                    key = f"azure_{service}_{location}".replace(" ", "_")
                    costs[key] = cost
            
            logger.info(f"Collected {len(costs)} Azure cost metrics")
            return costs
            
        except Exception as e:
            logger.error(f"Error collecting Azure costs: {e}")
            return {}


class GCPCostCollector:
    """Collect cost and usage data from GCP"""
    
    def __init__(self, project_id: str):
        self.project_id = project_id
        self.client = billing_v1.CloudBillingClient()
        
    def get_daily_costs(self, days_back: int = 1) -> Dict[str, float]:
        """Fetch daily costs for GCP services"""
        try:
            from google.cloud import bigquery
            
            bq_client = bigquery.Client(project=self.project_id)
            
            end_date = datetime.utcnow().date()
            start_date = end_date - timedelta(days=days_back)
            
            query = f"""
                SELECT
                    service.description as service,
                    location.region as region,
                    SUM(cost) as total_cost
                FROM `{self.project_id}.billing_dataset.gcp_billing_export_v1_*`
                WHERE _TABLE_SUFFIX BETWEEN FORMAT_DATE('%Y%m%d', DATE('{start_date}')) 
                    AND FORMAT_DATE('%Y%m%d', DATE('{end_date}'))
                GROUP BY service, region
            """
            
            query_job = bq_client.query(query)
            results = query_job.result()
            
            costs = {}
            for row in results:
                service = row.service or "Unknown"
                region = row.region or "Unknown"
                cost = float(row.total_cost or 0.0)
                
                key = f"gcp_{service}_{region}".replace(" ", "_")
                costs[key] = cost
            
            logger.info(f"Collected {len(costs)} GCP cost metrics")
            return costs
            
        except Exception as e:
            logger.error(f"Error collecting GCP costs: {e}")
            return {}


class CostCollector:
    """Unified cost collector for all cloud providers"""
    
    def __init__(self):
        self.aws_collector = AWSCostCollector()
        
        azure_subscription = os.getenv('AZURE_SUBSCRIPTION_ID')
        self.azure_collector = AzureCostCollector(azure_subscription) if azure_subscription else None
        
        gcp_project = os.getenv('GCP_PROJECT_ID')
        self.gcp_collector = GCPCostCollector(gcp_project) if gcp_project else None
        
        self.all_costs = {}
        
    def collect_all_costs(self) -> Dict[str, float]:
        """Collect costs from all available cloud providers"""
        logger.info("Starting cost collection...")
        self.all_costs = {}
        
        # Collect AWS costs
        try:
            aws_costs = self.aws_collector.get_daily_costs()
            self.all_costs.update(aws_costs)
        except Exception as e:
            logger.error(f"Failed to collect AWS costs: {e}")
        
        # Collect Azure costs
        if self.azure_collector:
            try:
                azure_costs = self.azure_collector.get_daily_costs()
                self.all_costs.update(azure_costs)
            except Exception as e:
                logger.error(f"Failed to collect Azure costs: {e}")
        
        # Collect GCP costs
        if self.gcp_collector:
            try:
                gcp_costs = self.gcp_collector.get_daily_costs()
                self.all_costs.update(gcp_costs)
            except Exception as e:
                logger.error(f"Failed to collect GCP costs: {e}")
        
        logger.info(f"Cost collection completed. Total metrics: {len(self.all_costs)}")
        return self.all_costs
    
    def get_costs(self) -> Dict[str, float]:
        """Get the latest collected costs"""
        return self.all_costs
    
    def get_total_cost(self) -> float:
        """Get total cost across all clouds and services"""
        return sum(float(cost) for cost in self.all_costs.values())
    
    def get_costs_by_cloud(self) -> Dict[str, float]:
        """Get costs grouped by cloud provider"""
        costs_by_cloud = {}
        for metric, cost in self.all_costs.items():
            if metric.startswith('aws_'):
                costs_by_cloud['aws'] = costs_by_cloud.get('aws', 0) + float(cost)
            elif metric.startswith('azure_'):
                costs_by_cloud['azure'] = costs_by_cloud.get('azure', 0) + float(cost)
            elif metric.startswith('gcp_'):
                costs_by_cloud['gcp'] = costs_by_cloud.get('gcp', 0) + float(cost)
        
        return costs_by_cloud


# Global collector instance
collector = CostCollector()


def scheduled_collection():
    """Scheduled cost collection task"""
    logger.info("Executing scheduled cost collection...")
    collector.collect_all_costs()
    
    # Log summary
    total_cost = collector.get_total_cost()
    costs_by_cloud = collector.get_costs_by_cloud()
    logger.info(f"Total daily cost: ${total_cost:.2f}")
    logger.info(f"Costs by cloud: {costs_by_cloud}")


def start_scheduler():
    """Start the cost collection scheduler"""
    logger.info("Starting cost collection scheduler...")
    
    # Initial collection
    collector.collect_all_costs()
    
    # Schedule daily collection at 00:05 UTC
    schedule.every().day.at("00:05").do(scheduled_collection)
    
    # Also collect every 6 hours for more frequent updates
    schedule.every(6).hours.do(scheduled_collection)
    
    while True:
        schedule.run_pending()
        time.sleep(60)


if __name__ == "__main__":
    # Run initial collection
    collector.collect_all_costs()
    logger.info("Cost collector module loaded successfully")
