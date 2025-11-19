"""Job run management endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from app.db.base import get_db
from app.models import ETLJobRun

router = APIRouter()


class JobRunResponse(BaseModel):
    """Job run response model."""

    id: int
    job_name: str
    status: str
    mode: str
    triggered_by: Optional[str]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    duration_ms: Optional[int]
    records_extracted: int
    records_inserted: int
    records_updated: int
    records_skipped: int
    records_failed: int
    error_message: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


@router.get("", response_model=List[JobRunResponse])
async def list_job_runs(
    pipeline: Optional[str] = Query(None, description="Filter by pipeline name"),
    status: Optional[str] = Query(None, description="Filter by status"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of results"),
    offset: int = Query(0, ge=0, description="Offset for pagination"),
    db: Session = Depends(get_db),
) -> List[JobRunResponse]:
    """List job runs with optional filters.

    Args:
        pipeline: Filter by pipeline name
        status: Filter by status (pending, running, succeeded, failed)
        limit: Maximum number of results
        offset: Offset for pagination
        db: Database session

    Returns:
        List of job runs
    """
    query = db.query(ETLJobRun)

    if pipeline:
        query = query.filter(ETLJobRun.job_name == pipeline)

    if status:
        query = query.filter(ETLJobRun.status == status)

    # Order by most recent first
    query = query.order_by(ETLJobRun.created_at.desc())

    # Apply pagination
    job_runs = query.offset(offset).limit(limit).all()

    return [JobRunResponse.from_orm(run) for run in job_runs]


@router.get("/{job_run_id}", response_model=JobRunResponse)
async def get_job_run(
    job_run_id: int,
    db: Session = Depends(get_db),
) -> JobRunResponse:
    """Get detailed information about a specific job run.

    Args:
        job_run_id: Job run ID
        db: Database session

    Returns:
        Job run details
    """
    job_run = db.query(ETLJobRun).filter(ETLJobRun.id == job_run_id).first()

    if not job_run:
        raise HTTPException(status_code=404, detail=f"Job run not found: {job_run_id}")

    return JobRunResponse.from_orm(job_run)
