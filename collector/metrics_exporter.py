
import time
import logging

from datetime import datetime
from prometheus_client import Gauge, start_http_server
from system_metrics import collect_system_metrics
from service_monitor import monitor_services
from database import persist_collection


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

SERVICE_DOWN = Gauge(
    "opsguard_service_down",
    "Service health check classified as down",
    ["service"]
)

SERVICE_RATE_LIMITED = Gauge(
    "opsguard_service_rate_limited",
    "Service API rate limit exceeded",
    ["service"]
)

SERVICE_RESTRICTED = Gauge(
    "opsguard_service_restricted",
    "Service access restricted",
    ["service"]
)

SERVICE_LAST_CHECK = Gauge(
    "opsguard_service_last_check_timestamp",
    "Timestamp of last actual service health check",
    ["service"]
)

LAST_COLLECTION = Gauge(
    "opsguard_last_collection_timestamp",
    "Timestamp of last successful collection"
)

DATABASE_PERSISTENCE = Gauge(
    "opsguard_database_persistence_success",
    "Result of the last database persistence attempt"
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
    services = monitor_services()

    CPU_USAGE.set(metrics["cpu"]["usage_percent"])
    MEMORY_USAGE.set(metrics["memory"]["usage_percent"])
    DISK_USAGE.set(metrics["disk"]["usage_percent"])

    for service in services:
        name = service["name"]
        status = service["status"]

        SERVICE_UP.labels(service=name).set(
            1 if status in ("UP", "DEGRADED") else 0
        )

        SERVICE_DOWN.labels(service=name).set(
            1 if status == "DOWN" else 0
        )

        SERVICE_RATE_LIMITED.labels(service=name).set(
            1 if status == "RATE_LIMITED" else 0
        )

        SERVICE_RESTRICTED.labels(service=name).set(
            1 if status == "RESTRICTED" else 0
        )

        SERVICE_LAST_CHECK.labels(service=name).set(
            datetime.fromisoformat(
                service["timestamp"]
            ).timestamp()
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

        if status == "RATE_LIMITED":
            logger.warning(
                "%s | API rate limit exceeded",
                name
            )

        elif status == "RESTRICTED":
            logger.warning(
                "%s | Access restricted",
                name
            )

        elif status == "DOWN":
            logger.error(
                "%s | Health check failed: %s",
                name,
                service["error"]
            )

    LAST_COLLECTION.set_to_current_time()

    try:
        persistence_success = persist_collection(
            metrics,
            services
        )

        DATABASE_PERSISTENCE.set(
            1 if persistence_success else 0
        )

        if not persistence_success:
            logger.warning(
                "Database persistence failed. "
                "Prometheus monitoring remains active."
            )

    except Exception:
        DATABASE_PERSISTENCE.set(0)

        logger.exception(
            "Unexpected database error. "
            "Prometheus monitoring remains active."
        )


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
