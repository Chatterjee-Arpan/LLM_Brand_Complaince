# azure opentelemetry integration

import os
import logging
from azure.monitor.opentelemetry import configure_azure_monitor

logger= logging.getLogger("brand-guardian-telemetry")

def setup_telemetry():
    '''
    Initializes Azure Monitor OpenTelemetry
    Tracks: HTTP requests, database queries, errors, performance metrics
    autocaptures every API request
    '''

    #retrieve the connection string
    connection_string = os.getenv("APPLICATIONINSIGHTS_CONNECTION_STRING")
    if not connection_string:
        logger.warning("No instrumentation key found. Telemetry is DISABLED")
        return
    
    #configuring azure monitor
    try:
        configure_azure_monitor(
            connection_string=connection_string,
            logger_name = "brand_guardian_tracing"
        )
        logger.info("Azure Monitor Tracking Enabled")
    except Exception as e:
        logger.error(f"Failed to Initialize Azure Montor: {e}")




