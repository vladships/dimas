"""Celery application configuration."""
from celery import Celery
from celery.schedules import crontab

from app.core.config import settings

# Create Celery instance
celery_app = Celery(
    "etl_platform",
    broker=settings.broker_url,
    backend=settings.result_backend,
    include=["app.scheduler.tasks"],
)

# Configure Celery
celery_app.conf.update(
    task_track_started=settings.celery_task_track_started,
    task_time_limit=settings.celery_task_time_limit,
    task_soft_time_limit=settings.celery_task_time_limit - 60,
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
)


def setup_beat_schedule() -> None:
    """Set up Celery beat schedule from pipeline configurations."""
    from app.pipelines import get_scheduled_pipelines

    schedule = {}

    # Add scheduled pipelines
    for pipeline in get_scheduled_pipelines():
        if pipeline.schedule_cron:
            # Parse cron expression (simplified - in production use celery.crontab properly)
            schedule[f"run-{pipeline.name}"] = {
                "task": "app.scheduler.tasks.run_pipeline_task",
                "schedule": crontab_from_string(pipeline.schedule_cron),
                "args": (pipeline.name, pipeline.mode, "scheduler"),
            }

    celery_app.conf.beat_schedule = schedule


def crontab_from_string(cron_str: str) -> crontab:
    """Parse cron string to celery crontab.

    Args:
        cron_str: Cron expression (e.g., "0 */4 * * *")

    Returns:
        Celery crontab instance
    """
    parts = cron_str.split()
    if len(parts) != 5:
        raise ValueError(f"Invalid cron expression: {cron_str}")

    minute, hour, day_of_month, month_of_year, day_of_week = parts

    return crontab(
        minute=minute,
        hour=hour,
        day_of_month=day_of_month,
        month_of_year=month_of_year,
        day_of_week=day_of_week,
    )
