"""FastAPI application main module."""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import os

from app.core.config import settings
from app.utils import setup_logging
from app.api import health, pipelines, jobs, checkpoints, metrics
from app.webui import router as webui_router

# Setup logging
setup_logging()

# Create FastAPI app
app = FastAPI(
    title="ETL Platform API",
    description="Enterprise ETL & Data Sync Platform",
    version=settings.app_version,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, prefix="", tags=["Health"])
app.include_router(pipelines.router, prefix="/pipelines", tags=["Pipelines"])
app.include_router(jobs.router, prefix="/jobs", tags=["Jobs"])
app.include_router(checkpoints.router, prefix="/checkpoints", tags=["Checkpoints"])
app.include_router(metrics.router, prefix="/metrics", tags=["Metrics"])
app.include_router(webui_router, prefix="", tags=["Web UI"])

# Mount static files for web UI (if directory exists)
static_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "webui", "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.on_event("startup")
async def startup_event():
    """Run on application startup."""
    from app.scheduler import setup_beat_schedule

    # Setup Celery beat schedule
    setup_beat_schedule()


@app.get("/")
async def root():
    """Root endpoint redirect to dashboard."""
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/dashboard")
