"""Celery tasks for pipeline execution."""
import logging
from typing import Optional, Dict, Any

from app.scheduler.celery_app import celery_app
from app.db.base import SessionLocal
from app.pipelines import PipelineRunner
from app.utils import setup_logging

logger = logging.getLogger(__name__)


@celery_app.task(name="app.scheduler.tasks.run_pipeline_task", bind=True)
def run_pipeline_task(
    self,
    pipeline_name: str,
    mode: Optional[str] = None,
    triggered_by: str = "scheduler",
) -> Dict[str, Any]:
    """Celery task to run a pipeline.

    Args:
        pipeline_name: Name of the pipeline to run
        mode: Override mode (full/incremental)
        triggered_by: Source that triggered the task

    Returns:
        Execution result dictionary
    """
    # Ensure logging is configured
    setup_logging()

    logger.info(f"Task {self.request.id}: Running pipeline {pipeline_name}")

    # Create database session
    session = SessionLocal()

    try:
        # Create and run pipeline
        runner = PipelineRunner(session)
        result = runner.run_pipeline(
            pipeline_name=pipeline_name,
            mode=mode,
            triggered_by=triggered_by,
        )

        logger.info(f"Task {self.request.id}: Pipeline {pipeline_name} completed with status {result['status']}")
        return result

    except Exception as e:
        logger.error(f"Task {self.request.id}: Pipeline {pipeline_name} failed: {e}", exc_info=True)
        raise

    finally:
        session.close()


@celery_app.task(name="app.scheduler.tasks.health_check_task")
def health_check_task() -> Dict[str, str]:
    """Health check task to verify Celery is working.

    Returns:
        Status dictionary
    """
    return {"status": "healthy", "service": "celery"}
