"""Metrics endpoints."""
from fastapi import APIRouter
from fastapi.responses import PlainTextResponse
from typing import Dict, Any

from app.utils import get_metrics_collector

router = APIRouter()


@router.get("", response_model=Dict[str, Any])
async def get_metrics_json() -> Dict[str, Any]:
    """Get metrics in JSON format.

    Returns:
        Dictionary of all metrics
    """
    collector = get_metrics_collector()
    return collector.get_metrics()


@router.get("/prometheus", response_class=PlainTextResponse)
async def get_metrics_prometheus() -> str:
    """Get metrics in Prometheus text format.

    Returns:
        Metrics in Prometheus format
    """
    collector = get_metrics_collector()
    return collector.get_prometheus_format()
