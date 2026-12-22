
import os
import logging
from pathlib import Path

import psycopg
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parents[1]

load_dotenv(BASE_DIR / ".env")

logger = logging.getLogger(__name__)


def get_connection():
    """Create a PostgreSQL database connection."""

    return psycopg.connect(
        host=os.getenv("POSTGRES_HOST", "127.0.0.1"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        connect_timeout=5
    )


def test_connection():
    """Validate database connectivity."""

    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT current_database(), current_user;"
                )

                database, user = cursor.fetchone()

                print("PostgreSQL connection successful!")
                print(f"Database: {database}")
                print(f"User: {user}")

        return True

    except (psycopg.Error, KeyError, ValueError) as error:
        logger.error("Database connection failed: %s", error)
        return False


def save_infrastructure_metrics(cursor, metrics):
    """Persist infrastructure monitoring metrics."""

    cursor.execute(
        """
        INSERT INTO opsguard.infrastructure_metrics (
            hostname,
            cpu_usage,
            memory_usage,
            disk_usage,
            collected_at
        )
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (hostname, collected_at)
        DO NOTHING;
        """,
        (
            metrics["hostname"],
            metrics["cpu"]["usage_percent"],
            metrics["memory"]["usage_percent"],
            metrics["disk"]["usage_percent"],
            metrics["timestamp"]
        )
    )


def save_service_checks(cursor, services):
    """Persist service health check results."""

    for service in services:
        cursor.execute(
            """
            SELECT id
            FROM opsguard.monitored_services
            WHERE name = %s
              AND is_active = TRUE;
            """,
            (service["name"],)
        )

        result = cursor.fetchone()

        if result is None:
            logger.warning(
                "Service not registered or inactive: %s",
                service["name"]
            )
            continue

        service_id = result[0]

        cursor.execute(
            """
            INSERT INTO opsguard.service_checks (
                service_id,
                status,
                http_status,
                response_time_ms,
                error_message,
                checked_at
            )
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (service_id, checked_at)
            DO NOTHING;
            """,
            (
                service_id,
                service["status"],
                service["status_code"],
                service["response_time_ms"],
                service["error"],
                service["timestamp"]
            )
        )


def persist_collection(metrics, services):
    """Persist a monitoring collection in one transaction."""

    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                save_infrastructure_metrics(cursor, metrics)
                save_service_checks(cursor, services)

        logger.info("Monitoring collection persisted successfully.")
        return True

    except (psycopg.Error, KeyError, ValueError, TypeError) as error:
        logger.error("Database persistence failed: %s", error)
        return False


if __name__ == "__main__":
    raise SystemExit(0 if test_connection() else 1)
