"""Checkpoint management endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from app.db.base import get_db
from app.models import ETLCheckpoint

router = APIRouter()


class CheckpointResponse(BaseModel):
    """Checkpoint response model."""

    id: int
    job_name: str
    checkpoint_type: str
    checkpoint_value: str
    last_run_id: Optional[int]
    updated_at: datetime

    class Config:
        from_attributes = True


@router.get("", response_model=List[CheckpointResponse])
async def list_checkpoints(
    db: Session = Depends(get_db),
) -> List[CheckpointResponse]:
    """List all checkpoints.

    Returns:
        List of checkpoints for all jobs
    """
    checkpoints = db.query(ETLCheckpoint).order_by(ETLCheckpoint.updated_at.desc()).all()

    return [CheckpointResponse.from_orm(cp) for cp in checkpoints]


@router.get("/{job_name}", response_model=CheckpointResponse)
async def get_checkpoint(
    job_name: str,
    db: Session = Depends(get_db),
) -> CheckpointResponse:
    """Get checkpoint for a specific job.

    Args:
        job_name: Job name
        db: Database session

    Returns:
        Checkpoint information
    """
    from fastapi import HTTPException

    checkpoint = (
        db.query(ETLCheckpoint)
        .filter(ETLCheckpoint.job_name == job_name)
        .order_by(ETLCheckpoint.updated_at.desc())
        .first()
    )

    if not checkpoint:
        raise HTTPException(status_code=404, detail=f"Checkpoint not found for job: {job_name}")

    return CheckpointResponse.from_orm(checkpoint)
