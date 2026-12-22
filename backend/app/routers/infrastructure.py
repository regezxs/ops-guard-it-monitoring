
from fastapi import APIRouter, Query

from backend.app.database import get_connection


router = APIRouter(
    prefix="/api/infrastructure",
    tags=["Infrastructure"]
)


@router.get("/latest")
def get_latest_metrics():
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    id,
                    hostname,
                    cpu_usage,
                    memory_usage,
                    disk_usage,
                    collected_at
                FROM opsguard.infrastructure_metrics
                ORDER BY collected_at DESC
                LIMIT 1;
                """
            )

            return cursor.fetchone()


@router.get("")
def get_infrastructure_history(
    limit: int = Query(default=100, ge=1, le=1000)
):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    id,
                    hostname,
                    cpu_usage,
                    memory_usage,
                    disk_usage,
                    collected_at
                FROM opsguard.infrastructure_metrics
                ORDER BY collected_at DESC
                LIMIT %s;
                """,
                (limit,)
            )

            records = cursor.fetchall()

    return {
        "total": len(records),
        "data": records
    }
