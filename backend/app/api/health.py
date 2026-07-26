"""Liveness, readiness, and dependency health endpoints."""

import shutil

import psutil
from fastapi import APIRouter, Response, status
from redis import Redis
from sqlalchemy import text

from app.core.config import settings
from app.database.session import engine

router = APIRouter(tags=["Operations"])


@router.get("/health/live")
async def liveness() -> dict[str, str]:
    """Return process liveness without checking external dependencies."""
    return {"status": "ok"}


@router.get("/health/ready")
async def readiness(response: Response) -> dict:
    """Check database, Redis, memory, disk, and optional GPU readiness."""
    dependencies: dict[str, str] = {}
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        dependencies["database"] = "ok"
    except Exception:
        dependencies["database"] = "unavailable"
    try:
        Redis.from_url(settings.redis_url).ping()
        dependencies["redis"] = "ok"
    except Exception:
        dependencies["redis"] = "unavailable"
    disk = shutil.disk_usage("/")
    dependencies["disk"] = "ok" if disk.free / disk.total > 0.05 else "low"
    dependencies["memory"] = (
        "ok" if psutil.virtual_memory().available > 100 * 1024 * 1024 else "low"
    )
    try:
        import torch

        dependencies["gpu"] = "ok" if torch.cuda.is_available() else "not_available"
    except ImportError:
        dependencies["gpu"] = "not_available"
    critical_dependencies = ("database", "redis")
    ready = all(
        dependencies[name] == "ok"
        for name in critical_dependencies
    )
    if not ready:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return {"status": "ok" if ready else "degraded", "dependencies": dependencies}
