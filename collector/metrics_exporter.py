import time
import logging

from prometheus_client import Gauge, start_http_server
from system_metrics import collect_system_metrics
from service_monitor import monitor_services


COLLECTION_INTERVAL = 30
EXPORTER_PORT = 8001

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger("OpsGuard")

CPU_USAGE = Gauge(
    "opsguard_cpu_usage_percent",
    "CPU usage percentage"
)

MEMORY_USAGE = Gauge(
    "opsguard_memory_usage_percent",
    "Memory usage percentage"
)

DISK_USAGE = Gauge(
    "opsguard_disk_usage_percent",
    "Disk usage percentage"
)

SERVICE_UP = Gauge(
    "opsguard_service_up",
    "Service health check success",
    ["service"]
)

SERVICE_LATENCY = Gauge(
    "opsguard_service_response_time_ms",
    "Service response time in milliseconds",
    ["service"]
)

SERVICE_HTTP_STATUS = Gauge(
    "opsguard_service_http_status",
    "HTTP response status code",
    ["service"]
)

SERVICE_STATUS = Gauge(
    "opsguard_service_status",
    "Current service operational status",
    ["service", "status"]
)

LAST_COLLECTION = Gauge(
    "opsguard_last_collection_timestamp",
    "Timestamp of last successful collection"
)

STATUSES = (
    "UP",
    "DEGRADED",
    "RESTRICTED",
    "RATE_LIMITED",
    "DOWN",
    "UNKNOWN"
)


def update_metrics():
    metrics = collect_system_metrics()

    CPU_USAGE.set(metrics["cpu"]["usage_percent"])
    MEMORY_USAGE.set(metrics["memory"]["usage_percent"])
    DISK_USAGE.set(metrics["disk"]["usage_percent"])

    for service in monitor_services():
        name = service["name"]
        status = service["status"]

        SERVICE_UP.labels(service=name).set(
            1 if status in ("UP", "DEGRADED") else 0
        )

        latency = service["response_time_ms"]

        SERVICE_LATENCY.labels(service=name).set(
            latency if latency is not None else float("nan")
        )

        SERVICE_HTTP_STATUS.labels(service=name).set(
            service["status_code"] or 0
        )

        for possible_status in STATUSES:
            SERVICE_STATUS.labels(
                service=name,
                status=possible_status
            ).set(
                1 if status == possible_status else 0
            )

    LAST_COLLECTION.set_to_current_time()


if __name__ == "__main__":
    start_http_server(
        EXPORTER_PORT,
        addr="127.0.0.1"
    )

    logger.info("OpsGuard metrics exporter started")
    logger.info("Metrics: http://localhost:8001/metrics")

    try:
        while True:
            try:
                update_metrics()
                logger.info("Metrics updated successfully")

            except Exception:
                logger.exception("Metric update failed")

            time.sleep(COLLECTION_INTERVAL)

    except KeyboardInterrupt:
        logger.info("Metrics exporter stopped")
