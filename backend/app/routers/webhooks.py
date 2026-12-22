
import hashlib
import json

from datetime import datetime
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field

from backend.app.database import get_connection


router = APIRouter(
    prefix="/api/webhooks",
    tags=["Webhooks"]
)


class AlertEvent(BaseModel):
    status: Literal["firing", "resolved"]
    labels: dict[str, str]
    annotations: dict[str, str] = Field(default_factory=dict)
    startsAt: datetime
    endsAt: datetime | None = None
    fingerprint: str | None = None


class AlertmanagerPayload(BaseModel):
    alerts: list[AlertEvent]


def get_fingerprint(alert):
    if alert.fingerprint:
        return alert.fingerprint

    labels = json.dumps(
        alert.labels,
        sort_keys=True
    )

    return hashlib.sha256(
        labels.encode()
    ).hexdigest()


def register_history(
    cursor,
    incident_id,
    event_type,
    previous_status,
    new_status,
    description
):
    cursor.execute(
        """
        INSERT INTO opsguard.incident_history (
            incident_id,
            event_type,
            previous_status,
            new_status,
            description,
            changed_by
        )
        VALUES (%s, %s, %s, %s, %s, %s);
        """,
        (
            incident_id,
            event_type,
            previous_status,
            new_status,
            description,
            "alertmanager"
        )
    )


def process_alert(cursor, alert):

    fingerprint = get_fingerprint(alert)

    cursor.execute(
        """
        SELECT pg_advisory_xact_lock(
            hashtextextended(%s, 0)
        );
        """,
        (fingerprint,)
    )

    cursor.execute(
        """
        SELECT id, status, started_at
        FROM opsguard.incidents
        WHERE fingerprint = %s
          AND started_at = %s
        ORDER BY id DESC
        LIMIT 1
        FOR UPDATE;
        """,
        (fingerprint, alert.startsAt)
    )

    incident = cursor.fetchone()

    if alert.status == "firing":

        if incident is not None:
            return "ignored"

        cursor.execute(
            """
            SELECT id
            FROM opsguard.incidents
            WHERE fingerprint = %s
              AND status IN ('OPEN', 'ACKNOWLEDGED');
            """,
            (fingerprint,)
        )

        if cursor.fetchone() is not None:
            return "ignored"

        service_id = None
        service_name = alert.labels.get("service")

        if service_name:
            cursor.execute(
                """
                SELECT id
                FROM opsguard.monitored_services
                WHERE name = %s;
                """,
                (service_name,)
            )

            service = cursor.fetchone()

            if service:
                service_id = service["id"]

        severity = alert.labels.get(
            "severity", "warning"
        ).lower()

        if severity not in (
            "info", "warning", "high", "critical"
        ):
            severity = "warning"

        title = alert.labels.get(
            "alertname", "Unknown alert"
        )

        description = alert.annotations.get(
            "description",
            alert.annotations.get("summary", "")
        )

        category = alert.labels.get(
            "category", "monitoring"
        )

        cursor.execute(
            """
            INSERT INTO opsguard.incidents (
                service_id,
                fingerprint,
                title,
                description,
                severity,
                category,
                status,
                source,
                started_at
            )
            VALUES (
                %s, %s, %s, %s, %s,
                %s, 'OPEN', 'alertmanager', %s
            )
            RETURNING id;
            """,
            (
                service_id,
                fingerprint,
                title[:200],
                description,
                severity,
                category[:50],
                alert.startsAt
            )
        )

        incident_id = cursor.fetchone()["id"]

        register_history(
            cursor,
            incident_id,
            "CREATED",
            None,
            "OPEN",
            "Incident created from Alertmanager."
        )

        return "created"

    if alert.status == "resolved":

        if incident is None:
            return "ignored"

        if incident["status"] == "RESOLVED":
            return "ignored"

        resolved_at = alert.endsAt

        if (
            resolved_at is None
            or resolved_at < incident["started_at"]
        ):
            return "ignored"

        cursor.execute(
            """
            UPDATE opsguard.incidents
            SET status = 'RESOLVED',
                resolved_at = %s
            WHERE id = %s;
            """,
            (resolved_at, incident["id"])
        )

        register_history(
            cursor,
            incident["id"],
            "RESOLVED",
            incident["status"],
            "RESOLVED",
            "Recovery detected by Alertmanager."
        )

        return "resolved"

    return "ignored"


@router.post("/alertmanager")
def receive_alertmanager(payload: AlertmanagerPayload):

    results = {
        "created": 0,
        "resolved": 0,
        "ignored": 0
    }

    with get_connection() as connection:
        with connection.cursor() as cursor:

            for alert in payload.alerts:
                result = process_alert(cursor, alert)
                results[result] += 1

    return {
        "status": "processed",
        "received": len(payload.alerts),
        **results
    }
