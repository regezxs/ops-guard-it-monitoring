import time
import json
import logging

from system_metrics import collect_system_metrics
from alert_rules import evaluate_metrics
from service_monitor import monitor_services


COLLECTION_INTERVAL = 30

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger("OpsGuard")


def process_alerts(alerts):
    for alert in alerts:
        resource = alert["resource"].upper()
        usage = alert["usage_percent"]
        severity = alert["severity"]

        message = (
            f"{resource} | Usage: {usage}% | "
            f"Severity: {severity}"
        )

        if severity == "CRITICAL":
            logger.critical(message)

        elif severity == "HIGH":
            logger.error(message)

        elif severity == "WARNING":
            logger.warning(message)

        else:
            logger.info(message)


def process_services(services):
    for service in services:
        message = (
            f"SERVICE | {service['name']} | "
            f"Status: {service['status']} | "
            f"HTTP: {service['status_code']} | "
            f"Latency: {service['response_time_ms']} ms"
        )

        if service["status"] == "DOWN":
            logger.error(message)

        elif service["status"] != "UP":
            logger.warning(message)

        else:
            logger.info(message)


def start_monitoring():
    logger.info("OpsGuard monitoring service started")
    logger.info(
        "Collection interval: %s seconds",
        COLLECTION_INTERVAL
    )

    while True:
        try:
            metrics = collect_system_metrics()

            alerts = evaluate_metrics(metrics)
            services = monitor_services()

            metrics["alerts"] = alerts
            metrics["services"] = services

            process_alerts(alerts)
            process_services(services)

            print(
                json.dumps(metrics, indent=4),
                flush=True
            )

        except Exception:
            logger.exception("Monitoring cycle failed")

        time.sleep(COLLECTION_INTERVAL)


if __name__ == "__main__":
    try:
        start_monitoring()

    except KeyboardInterrupt:
        logger.info("OpsGuard monitoring service stopped")
