import os
import json
import logging
from http.server import HTTPServer, BaseHTTPRequestHandler
from threading import Thread
from cost_collector import CostCollector

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global cost collector
collector = CostCollector()


class MetricsHandler(BaseHTTPRequestHandler):
    """HTTP request handler for Prometheus metrics endpoint"""
    
    def do_GET(self):
        """Handle GET requests"""
        if self.path == '/metrics':
            self.send_metrics()
        elif self.path == '/health':
            self.send_health()
        elif self.path == '/':
            self.send_index()
        else:
            self.send_error(404)
    
    def send_metrics(self):
        """Send Prometheus format metrics"""
        try:
            metrics_text = self.generate_prometheus_metrics()
            
            self.send_response(200)
            self.send_header('Content-type', 'text/plain; charset=utf-8')
            self.end_headers()
            self.wfile.write(metrics_text.encode('utf-8'))
            
        except Exception as e:
            logger.error(f"Error generating metrics: {e}")
            self.send_error(500)
    
    def send_health(self):
        """Send health check response"""
        response = {
            'status': 'healthy',
            'collector_status': 'ready'
        }
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(response).encode('utf-8'))
    
    def send_index(self):
        """Send index page"""
        html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Multi-Cloud Cost Dashboard</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 20px; }
                h1 { color: #333; }
                a { color: #0066cc; text-decoration: none; margin-right: 20px; }
                a:hover { text-decoration: underline; }
            </style>
        </head>
        <body>
            <h1>Multi-Cloud Cost Dashboard Exporter</h1>
            <p>Available endpoints:</p>
            <ul>
                <li><a href="/metrics">/metrics</a> - Prometheus metrics</li>
                <li><a href="/health">/health</a> - Health check</li>
            </ul>
        </body>
        </html>
        """
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))
    
    def send_error(self, code):
        """Send error response"""
        self.send_response(code)
        self.send_header('Content-type', 'text/plain')
        self.end_headers()
        self.wfile.write(f"Error: {code}".encode('utf-8'))
    
    def generate_prometheus_metrics(self) -> str:
        """Generate metrics in Prometheus text format"""
        lines = []
        
        # Helper METRICS
        lines.append("# HELP cloud_costs_usd Daily costs in USD by cloud provider and service")
        lines.append("# TYPE cloud_costs_usd gauge")
        
        # Get all costs
        costs = collector.get_costs()
        
        for metric_key, cost_value in costs.items():
            # Parse metric key: aws_service_region, azure_service_location, gcp_service_region
            parts = metric_key.split('_', 2)
            
            if len(parts) >= 3:
                cloud = parts[0]
                service = parts[1]
                location = '_'.join(parts[2:])
                
                # Create Prometheus metric
                metric_name = f"cloud_costs_usd"
                labels = f'cloud="{cloud}",service="{service}",location="{location}"'
                lines.append(f"{metric_name}{{{labels}}} {float(cost_value):.4f}")
        
        # Total cost metric
        total_cost = collector.get_total_cost()
        lines.append("\n# HELP total_cloud_costs_usd Total cost across all clouds")
        lines.append("# TYPE total_cloud_costs_usd gauge")
        lines.append(f"total_cloud_costs_usd {float(total_cost):.4f}")
        
        # Costs by cloud
        lines.append("\n# HELP cloud_total_costs_usd Total cost by cloud provider")
        lines.append("# TYPE cloud_total_costs_usd gauge")
        
        costs_by_cloud = collector.get_costs_by_cloud()
        for cloud, cost in costs_by_cloud.items():
            lines.append(f'cloud_total_costs_usd{{cloud="{cloud}"}} {float(cost):.4f}')
        
        return '\n'.join(lines) + '\n'
    
    def log_message(self, format, *args):
        """Suppress default HTTP logging"""
        logger.debug(format % args)


class PrometheusExporter:
    """Prometheus exporter for multi-cloud costs"""
    
    def __init__(self, host: str = '0.0.0.0', port: int = 8000):
        self.host = host
        self.port = port
        self.server = None
        self.thread = None
    
    def start(self):
        """Start the exporter server"""
        logger.info(f"Starting Prometheus exporter on {self.host}:{self.port}")
        
        self.server = HTTPServer((self.host, self.port), MetricsHandler)
        self.thread = Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        
        logger.info(f"Exporter started successfully")
    
    def stop(self):
        """Stop the exporter server"""
        if self.server:
            logger.info("Stopping exporter...")
            self.server.shutdown()
    
    def join(self):
        """Wait for server thread to complete"""
        if self.thread:
            self.thread.join()


def start_exporter_and_collector():
    """Start both the exporter and cost collection"""
    # Initial cost collection
    logger.info("Performing initial cost collection...")
    collector.collect_all_costs()
    
    # Start exporter
    exporter = PrometheusExporter(
        host=os.getenv('EXPORTER_HOST', '0.0.0.0'),
        port=int(os.getenv('EXPORTER_PORT', 8000))
    )
    exporter.start()
    
    # Start cost collection scheduler in background
    from cost_collector import start_scheduler
    scheduler_thread = Thread(target=start_scheduler, daemon=True)
    scheduler_thread.start()
    
    try:
        exporter.join()
    except KeyboardInterrupt:
        logger.info("Shutting down...")
        exporter.stop()


if __name__ == "__main__":
    start_exporter_and_collector()
