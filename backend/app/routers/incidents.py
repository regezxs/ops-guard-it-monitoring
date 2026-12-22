
from typing import Literal

from fastapi import APIRouter, HTTPException, Query

from backend.app.database import get_connection
from backend.app.schemas import IncidentAcknowledge


router = APIRouter(
    prefix="/api/incidents",
    tags=["Incidents"]
)


@router.get("")
def get_incidents(
    status: Literal[
        "OPEN",
        "ACKNOWLEDGED",
        "RESOLVED"
    ] | None = None,
    severity: Literal[
        "info",
        "warning",
        "high",
        "critical"
    ] | None = None,
    limit: int = Query(default=100, ge=1, le=1000)
):
    conditions = []
    parameters = []

    if status:
        conditions.append("i.status = %s")
        parameters.append(status)

    if severity:
        conditions.append("i.severity = %s")
        parameters.append(severity)

    query = """
        SELECT
            i.*,
            s.name AS service_name
        FROM opsguard.incidents i
        LEFT JOIN opsguard.monitored_services s
            ON s.id = i.service_id
    """

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    query += " ORDER BY i.started_at DESC LIMIT %s"

    parameters.append(limit)

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(query, parameters)
            records = cursor.fetchall()

    return {
        "total": len(records),
        "data": records
    }


@router.get("/{incident_id}")
def get_incident(incident_id: int):

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    i.*,
                    s.name AS service_name
                FROM opsguard.incidents i
                LEFT JOIN opsguard.monitored_services s
                    ON s.id = i.service_id
                WHERE i.id = %s;
                """,
                (incident_id,)
            )

            incident = cursor.fetchone()

            if incident is None:
                raise HTTPException(
                    status_code=404,
                    detail="Incident not found"
                )

    return incident


@router.get("/{incident_id}/history")
def get_incident_history(incident_id: int):

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id
                FROM opsguard.incidents
                WHERE id = %s;
                """,
                (incident_id,)
            )

            if cursor.fetchone() is None:
                raise HTTPException(
                    status_code=404,
                    detail="Incident not found"
                )

            cursor.execute(
                """
                SELECT *
                FROM opsguard.incident_history
                WHERE incident_id = %s
                ORDER BY created_at DESC, id DESC;
                """,
                (incident_id,)
            )

            records = cursor.fetchall()

    return {
        "incident_id": incident_id,
        "total": len(records),
        "data": records
    }


@router.patch("/{incident_id}/acknowledge")
def acknowledge_incident(
    incident_id: int,
    payload: IncidentAcknowledge
):
    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT id, status
                FROM opsguard.incidents
                WHERE id = %s
                FOR UPDATE;
                """,
                (incident_id,)
            )

            incident = cursor.fetchone()

            if incident is None:
                raise HTTPException(
                    status_code=404,
                    detail="Incident not found"
                )

            if incident["status"] == "RESOLVED":
                raise HTTPException(
                    status_code=409,
                    detail="Resolved incidents cannot be acknowledged"
                )

            if incident["status"] == "ACKNOWLEDGED":
                return {
                    "incident_id": incident_id,
                    "status": "ACKNOWLEDGED",
                    "message": "Incident already acknowledged"
                }

            cursor.execute(
                """
                UPDATE opsguard.incidents
                SET status = 'ACKNOWLEDGED'
                WHERE id = %s;
                """,
                (incident_id,)
            )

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
                    "ACKNOWLEDGED",
                    "OPEN",
                    "ACKNOWLEDGED",
                    payload.description,
                    payload.changed_by
                )
            )

    return {
        "incident_id": incident_id,
        "status": "ACKNOWLEDGED",
        "message": "Incident acknowledged successfully"
    }
