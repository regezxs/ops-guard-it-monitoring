
from fastapi import APIRouter

from backend.app.database import get_connection


router = APIRouter(
    prefix="/api/overview",
    tags=["Overview"]
)


@router.get("")
def get_operational_overview():

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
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

            infrastructure = cursor.fetchone()

            cursor.execute(
                """
                WITH latest_checks AS (
                    SELECT
                        s.id,
                        COALESCE(c.status, 'UNKNOWN') AS status,
                        c.response_time_ms
                    FROM opsguard.monitored_services s
                    LEFT JOIN LATERAL (
                        SELECT status, response_time_ms
                        FROM opsguard.service_checks
                        WHERE service_id = s.id
                        ORDER BY checked_at DESC
                        LIMIT 1
                    ) c ON TRUE
                    WHERE s.is_active = TRUE
                )
                SELECT
                    COUNT(*) AS total_services,

                    COUNT(*) FILTER (
                        WHERE status = 'UP'
                    ) AS services_up,

                    COUNT(*) FILTER (
                        WHERE status = 'DEGRADED'
                    ) AS services_degraded,

                    COUNT(*) FILTER (
                        WHERE status = 'DOWN'
                    ) AS services_down,

                    COUNT(*) FILTER (
                        WHERE status = 'RATE_LIMITED'
                    ) AS services_rate_limited,

                    COUNT(*) FILTER (
                        WHERE status = 'RESTRICTED'
                    ) AS services_restricted,

                    COUNT(*) FILTER (
                        WHERE status = 'UNKNOWN'
                    ) AS services_unknown,

                    ROUND(
                        AVG(response_time_ms) FILTER (
                            WHERE status IN ('UP', 'DEGRADED')
                        ), 2
                    ) AS average_response_time_ms,

                    COALESCE(
                        ROUND(
                            100.0 * COUNT(*) FILTER (
                                WHERE status IN ('UP', 'DEGRADED')
                            ) / NULLIF(COUNT(*), 0),
                            2
                        ), 0
                    ) AS health_check_success_percent

                FROM latest_checks;
                """
            )

            services = cursor.fetchone()

            cursor.execute(
                """
                SELECT
                    COUNT(*) AS total_incidents,

                    COUNT(*) FILTER (
                        WHERE status = 'OPEN'
                    ) AS open_incidents,

                    COUNT(*) FILTER (
                        WHERE status = 'ACKNOWLEDGED'
                    ) AS acknowledged_incidents,

                    COUNT(*) FILTER (
                        WHERE status = 'RESOLVED'
                    ) AS resolved_incidents,

                    COUNT(*) FILTER (
                        WHERE severity = 'critical'
                        AND status IN ('OPEN', 'ACKNOWLEDGED')
                    ) AS critical_active_incidents

                FROM opsguard.incidents;
                """
            )

            incidents = cursor.fetchone()

    return {
        "infrastructure": infrastructure,
        "services": services,
        "incidents": incidents
    }
