
import logging

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from backend.app.database import get_connection
from backend.app.routers import (
    infrastructure,
    services,
    overview,
    incidents,
    webhooks
)


logger = logging.getLogger("OpsGuard.API")


app = FastAPI(
    title="OpsGuard API",
    description=(
        "IT Operations, Infrastructure Monitoring "
        "and Incident Management API"
    ),
    version="1.0.0"
)


app.include_router(overview.router)
app.include_router(infrastructure.router)
app.include_router(services.router)
app.include_router(incidents.router)
app.include_router(webhooks.router)


@app.get("/", tags=["System"])
def root():
    return {
        "application": "OpsGuard",
        "version": "1.0.0",
        "status": "running",
        "documentation": "/docs"
    }


@app.get("/health", tags=["System"])
def health_check():
    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1;")
                cursor.fetchone()

        return {
            "status": "healthy",
            "api": "online",
            "database": "connected"
        }

    except Exception:
        logger.exception("Database health check failed")

        return JSONResponse(
            status_code=503,
            content={
                "status": "degraded",
                "api": "online",
                "database": "disconnected"
            }
        )
