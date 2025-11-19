"""Web UI dashboard routes."""
from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import desc
import os

from app.db.base import get_db
from app.models import ETLJobRun
from app.pipelines import list_pipelines

router = APIRouter()

# Setup Jinja2 templates
templates_dir = os.path.join(os.path.dirname(__file__), "templates")
templates = Jinja2Templates(directory=templates_dir)


@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, db: Session = Depends(get_db)):
    """Render dashboard page.

    Args:
        request: FastAPI request
        db: Database session

    Returns:
        HTML dashboard page
    """
    # Get pipelines
    pipelines = list_pipelines()

    # Get recent job runs
    recent_runs = (
        db.query(ETLJobRun)
        .order_by(desc(ETLJobRun.created_at))
        .limit(20)
        .all()
    )

    # Calculate stats
    total_runs = db.query(ETLJobRun).count()
    succeeded_runs = db.query(ETLJobRun).filter_by(status="succeeded").count()
    failed_runs = db.query(ETLJobRun).filter_by(status="failed").count()
    running_runs = db.query(ETLJobRun).filter_by(status="running").count()

    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "pipelines": pipelines,
            "recent_runs": recent_runs,
            "stats": {
                "total": total_runs,
                "succeeded": succeeded_runs,
                "failed": failed_runs,
                "running": running_runs,
            },
        },
    )


@router.get("/pipelines-page", response_class=HTMLResponse)
async def pipelines_page(request: Request):
    """Render pipelines page.

    Args:
        request: FastAPI request

    Returns:
        HTML pipelines page
    """
    pipelines = list_pipelines()

    return templates.TemplateResponse(
        "pipelines.html",
        {
            "request": request,
            "pipelines": pipelines,
        },
    )


@router.get("/jobs-page", response_class=HTMLResponse)
async def jobs_page(request: Request, db: Session = Depends(get_db)):
    """Render jobs history page.

    Args:
        request: FastAPI request
        db: Database session

    Returns:
        HTML jobs page
    """
    job_runs = (
        db.query(ETLJobRun)
        .order_by(desc(ETLJobRun.created_at))
        .limit(100)
        .all()
    )

    return templates.TemplateResponse(
        "jobs.html",
        {
            "request": request,
            "job_runs": job_runs,
        },
    )
