
import logging

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles

from backend.app.database import get_connection
from backend.app.routers import (
    infrastructure,
    services,
    overview,
    incidents,
    webhooks
)


logger = logging.getLogger("OpsGuard.API")

BASE_DIR = Path(__file__).resolve().parents[2]
FRONTEND_DIR = BASE_DIR / "frontend"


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


app.mount(
    "/static",
    StaticFiles(directory=str(FRONTEND_DIR)),
    name="static"
)


@app.get("/dashboard", include_in_schema=False)
def dashboard():
    return FileResponse(
        FRONTEND_DIR / "index.html"
    )


@app.get("/", tags=["System"])
def root():
    return {
        "application": "OpsGuard",
        "version": "1.0.0",
        "status": "running",
        "documentation": "/docs",
        "dashboard": "/dashboard"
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
