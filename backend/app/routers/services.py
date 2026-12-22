
from fastapi import APIRouter, HTTPException, Query

from backend.app.database import get_connection


router = APIRouter(
    prefix="/api/services",
    tags=["Services"]
)


@router.get("")
def get_services():
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    s.id,
                    s.name,
                    s.url,
                    s.check_interval,
                    s.is_active,
                    COALESCE(c.status, 'UNKNOWN') AS status,
                    c.http_status,
                    c.response_time_ms,
                    c.error_message,
                    c.checked_at
                FROM opsguard.monitored_services s
                LEFT JOIN LATERAL (
                    SELECT *
                    FROM opsguard.service_checks
                    WHERE service_id = s.id
                    ORDER BY checked_at DESC
                    LIMIT 1
                ) c ON TRUE
                WHERE s.is_active = TRUE
                ORDER BY s.name;
                """
            )

            records = cursor.fetchall()

    return {
        "total": len(records),
        "data": records
    }


@router.get("/{service_id}/history")
def get_service_history(
    service_id: int,
    limit: int = Query(default=100, ge=1, le=1000)
):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, name
                FROM opsguard.monitored_services
                WHERE id = %s;
                """,
                (service_id,)
            )

            service = cursor.fetchone()

            if service is None:
                raise HTTPException(
                    status_code=404,
                    detail="Service not found"
                )

            cursor.execute(
                """
                SELECT
                    id,
                    status,
                    http_status,
                    response_time_ms,
                    error_message,
                    checked_at
                FROM opsguard.service_checks
                WHERE service_id = %s
                ORDER BY checked_at DESC
                LIMIT %s;
                """,
                (service_id, limit)
            )

            records = cursor.fetchall()

    return {
        "service": service,
        "total": len(records),
        "data": records
    }
