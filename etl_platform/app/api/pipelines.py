"""Pipeline management endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
from pydantic import BaseModel

from app.db.base import get_db
from app.pipelines import list_pipelines, get_pipeline_config
from app.scheduler.tasks import run_pipeline_task

router = APIRouter()


class PipelineResponse(BaseModel):
    """Pipeline response model."""

    name: str
    description: str
    source_type: str
    source_resource: str
    sink_table: str
    mode: str
    schedule_cron: Optional[str]
    enabled: bool


class PipelineRunRequest(BaseModel):
    """Pipeline run request model."""

    mode: Optional[str] = None


class PipelineRunResponse(BaseModel):
    """Pipeline run response model."""

    status: str
    task_id: str
    pipeline_name: str
    mode: str
    message: str


@router.get("", response_model=List[PipelineResponse])
async def list_all_pipelines() -> List[PipelineResponse]:
    """List all configured pipelines.

    Returns list of pipeline configurations with schedules and status.
    """
    pipelines = list_pipelines()

    return [
        PipelineResponse(
            name=p.name,
            description=p.description,
            source_type=p.source_type,
            source_resource=p.source_resource,
            sink_table=p.sink_table,
            mode=p.mode,
            schedule_cron=p.schedule_cron,
            enabled=p.enabled,
        )
        for p in pipelines
    ]


@router.get("/{pipeline_name}", response_model=PipelineResponse)
async def get_pipeline(pipeline_name: str) -> PipelineResponse:
    """Get pipeline configuration by name.

    Args:
        pipeline_name: Pipeline name

    Returns:
        Pipeline configuration
    """
    config = get_pipeline_config(pipeline_name)

    if not config:
        raise HTTPException(status_code=404, detail=f"Pipeline not found: {pipeline_name}")

    return PipelineResponse(
        name=config.name,
        description=config.description,
        source_type=config.source_type,
        source_resource=config.source_resource,
        sink_table=config.sink_table,
        mode=config.mode,
        schedule_cron=config.schedule_cron,
        enabled=config.enabled,
    )


@router.post("/{pipeline_name}/run", response_model=PipelineRunResponse)
async def trigger_pipeline(
    pipeline_name: str,
    request: PipelineRunRequest = PipelineRunRequest(),
) -> PipelineRunResponse:
    """Trigger a pipeline run.

    Args:
        pipeline_name: Pipeline name
        request: Run request with optional mode override

    Returns:
        Task execution information
    """
    config = get_pipeline_config(pipeline_name)

    if not config:
        raise HTTPException(status_code=404, detail=f"Pipeline not found: {pipeline_name}")

    if not config.enabled:
        raise HTTPException(status_code=400, detail=f"Pipeline is disabled: {pipeline_name}")

    # Use provided mode or default from config
    mode = request.mode or config.mode

    # Enqueue task
    task = run_pipeline_task.delay(pipeline_name, mode, "api")

    return PipelineRunResponse(
        status="enqueued",
        task_id=task.id,
        pipeline_name=pipeline_name,
        mode=mode,
        message=f"Pipeline {pipeline_name} enqueued for execution",
    )
