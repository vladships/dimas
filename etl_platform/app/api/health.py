"""Health check endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Dict, Any
import redis

from app.db.base import get_db
from app.core.config import settings

router = APIRouter()


@router.get("/health")
async def health_check(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Health check endpoint.

    Returns system health status including database and Redis connectivity.
    """
    health_status = {
        "status": "healthy",
        "service": "etl-platform",
        "version": settings.app_version,
        "environment": settings.environment,
        "components": {},
    }

    # Check database
    try:
        db.execute("SELECT 1")
        health_status["components"]["database"] = {
            "status": "healthy",
            "url": f"{settings.postgres_host}:{settings.postgres_port}/{settings.postgres_db}",
        }
    except Exception as e:
        health_status["status"] = "unhealthy"
        health_status["components"]["database"] = {
            "status": "unhealthy",
            "error": str(e),
        }

    # Check Redis
    try:
        r = redis.from_url(settings.redis_url)
        r.ping()
        health_status["components"]["redis"] = {
            "status": "healthy",
            "url": f"{settings.redis_host}:{settings.redis_port}",
        }
    except Exception as e:
        health_status["status"] = "unhealthy"
        health_status["components"]["redis"] = {
            "status": "unhealthy",
            "error": str(e),
        }

    return health_status
