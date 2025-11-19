"""Pipeline runner implementation."""
import logging
from typing import Dict, Any, Optional
from datetime import datetime
from sqlalchemy.orm import Session

from app.pipelines.config import get_pipeline_config
from app.models import ETLJob, ETLJobRun, ETLCheckpoint
from app.sources.netsuite import NetSuiteTransactionExtractor, NetSuiteCustomerExtractor
from app.sources.github import GitHubRepositoryExtractor, GitHubCommitExtractor
from app.sinks.postgres import (
    NetSuiteTransactionLoader,
    NetSuiteCustomerLoader,
    GitHubRepositoryLoader,
    GitHubCommitLoader,
)
from app.utils import Timer, record_job_started, record_job_succeeded, record_job_failed, record_records_processed
from app.core.config import settings

logger = logging.getLogger(__name__)


class PipelineRunner:
    """Execute ETL pipelines."""

    def __init__(self, session: Session):
        """Initialize pipeline runner.

        Args:
            session: Database session
        """
        self.session = session

    def _get_or_create_job(self, pipeline_name: str) -> ETLJob:
        """Get or create ETL job record.

        Args:
            pipeline_name: Pipeline name

        Returns:
            ETL job instance
        """
        config = get_pipeline_config(pipeline_name)
        if not config:
            raise ValueError(f"Unknown pipeline: {pipeline_name}")

        job = self.session.query(ETLJob).filter_by(name=pipeline_name).first()

        if not job:
            job = ETLJob(
                name=config.name,
                description=config.description,
                source_type=config.source_type,
                source_resource=config.source_resource,
                sink_table=config.sink_table,
                mode=config.mode,
                schedule_cron=config.schedule_cron,
                enabled=config.enabled,
            )
            self.session.add(job)
            self.session.commit()
            logger.info(f"Created job record for pipeline: {pipeline_name}")

        return job

    def _create_job_run(self, job: ETLJob, mode: str, triggered_by: str) -> ETLJobRun:
        """Create job run record.

        Args:
            job: ETL job
            mode: Run mode (full/incremental)
            triggered_by: Trigger source

        Returns:
            Job run instance
        """
        job_run = ETLJobRun(
            job_id=job.id,
            job_name=job.name,
            status="pending",
            mode=mode,
            triggered_by=triggered_by,
        )
        self.session.add(job_run)
        self.session.commit()
        return job_run

    def _get_checkpoint(self, job: ETLJob) -> Optional[str]:
        """Get latest checkpoint value for a job.

        Args:
            job: ETL job

        Returns:
            Checkpoint value or None
        """
        checkpoint = (
            self.session.query(ETLCheckpoint)
            .filter_by(job_id=job.id)
            .order_by(ETLCheckpoint.updated_at.desc())
            .first()
        )

        if checkpoint:
            return checkpoint.checkpoint_value

        return None

    def _update_checkpoint(self, job: ETLJob, job_run: ETLJobRun, checkpoint_value: str) -> None:
        """Update checkpoint for a job.

        Args:
            job: ETL job
            job_run: Job run
            checkpoint_value: New checkpoint value
        """
        checkpoint = self.session.query(ETLCheckpoint).filter_by(job_id=job.id).first()

        if checkpoint:
            checkpoint.checkpoint_value = checkpoint_value
            checkpoint.last_run_id = job_run.id
            checkpoint.updated_at = datetime.utcnow()
        else:
            checkpoint = ETLCheckpoint(
                job_id=job.id,
                job_name=job.name,
                checkpoint_type="timestamp",
                checkpoint_value=checkpoint_value,
                last_run_id=job_run.id,
            )
            self.session.add(checkpoint)

        self.session.commit()

    def run_pipeline(
        self,
        pipeline_name: str,
        mode: Optional[str] = None,
        triggered_by: str = "manual",
    ) -> Dict[str, Any]:
        """Run a pipeline.

        Args:
            pipeline_name: Pipeline name
            mode: Override mode (full/incremental), uses config default if not provided
            triggered_by: Trigger source (manual, api, scheduler, cli)

        Returns:
            Execution result dictionary
        """
        config = get_pipeline_config(pipeline_name)
        if not config:
            raise ValueError(f"Unknown pipeline: {pipeline_name}")

        # Use provided mode or default from config
        run_mode = mode or config.mode

        logger.info(f"Starting pipeline: {pipeline_name} (mode: {run_mode})")

        # Get or create job record
        job = self._get_or_create_job(pipeline_name)

        # Create job run record
        job_run = self._create_job_run(job, run_mode, triggered_by)

        # Record metrics
        record_job_started(pipeline_name)

        try:
            with Timer() as timer:
                # Update status to running
                job_run.status = "running"
                job_run.started_at = datetime.utcnow()
                self.session.commit()

                # Execute pipeline
                if config.source_type == "netsuite" and config.source_resource == "transactions":
                    stats = self._run_netsuite_transactions(job, job_run, run_mode)
                elif config.source_type == "netsuite" and config.source_resource == "customers":
                    stats = self._run_netsuite_customers(job, job_run, run_mode)
                elif config.source_type == "github" and config.source_resource == "repos":
                    stats = self._run_github_repos(job, job_run, run_mode)
                elif config.source_type == "github" and config.source_resource == "commits":
                    stats = self._run_github_commits(job, job_run, run_mode)
                else:
                    raise ValueError(f"Unsupported source: {config.source_type}.{config.source_resource}")

                # Update job run with success
                job_run.status = "succeeded"
                job_run.completed_at = datetime.utcnow()
                job_run.duration_ms = timer.duration_ms
                job_run.records_extracted = stats.get("records_extracted", 0)
                job_run.records_inserted = stats.get("records_inserted", 0)
                job_run.records_updated = stats.get("records_updated", 0)
                job_run.records_skipped = stats.get("records_skipped", 0)
                job_run.records_failed = stats.get("records_failed", 0)
                self.session.commit()

                # Record metrics
                record_job_succeeded(pipeline_name, timer.duration_ms / 1000.0)
                record_records_processed(pipeline_name, stats.get("records_extracted", 0))

                logger.info(f"Pipeline {pipeline_name} completed successfully")

                return {
                    "status": "succeeded",
                    "job_run_id": job_run.id,
                    "duration_ms": timer.duration_ms,
                    "stats": stats,
                }

        except Exception as e:
            logger.error(f"Pipeline {pipeline_name} failed: {e}", exc_info=True)

            # Update job run with failure
            job_run.status = "failed"
            job_run.completed_at = datetime.utcnow()
            job_run.error_message = str(e)
            job_run.error_details = str(e.__class__.__name__)

            if hasattr(timer, "duration_ms") and timer.duration_ms:
                job_run.duration_ms = timer.duration_ms
                record_job_failed(pipeline_name, timer.duration_ms / 1000.0)

            self.session.commit()

            return {
                "status": "failed",
                "job_run_id": job_run.id,
                "error": str(e),
            }

    def _run_netsuite_transactions(self, job: ETLJob, job_run: ETLJobRun, mode: str) -> Dict[str, int]:
        """Run NetSuite transactions pipeline.

        Args:
            job: ETL job
            job_run: Job run
            mode: Run mode

        Returns:
            Execution statistics
        """
        extractor = NetSuiteTransactionExtractor()
        loader = NetSuiteTransactionLoader(self.session, batch_size=settings.default_batch_size)

        # Extract data
        if mode == "incremental":
            checkpoint_str = self._get_checkpoint(job)
            if checkpoint_str:
                checkpoint_dt = datetime.fromisoformat(checkpoint_str)
                records = extractor.extract_incremental(checkpoint_dt)
            else:
                logger.warning("No checkpoint found for incremental run, performing full load")
                records = extractor.extract_full()
        else:
            records = extractor.extract_full()

        # Load data
        load_stats = loader.load(records)

        # Update checkpoint
        if mode == "incremental" and records:
            latest_timestamp = datetime.utcnow().isoformat()
            self._update_checkpoint(job, job_run, latest_timestamp)

        return {
            "records_extracted": len(records),
            **load_stats,
        }

    def _run_netsuite_customers(self, job: ETLJob, job_run: ETLJobRun, mode: str) -> Dict[str, int]:
        """Run NetSuite customers pipeline.

        Args:
            job: ETL job
            job_run: Job run
            mode: Run mode

        Returns:
            Execution statistics
        """
        extractor = NetSuiteCustomerExtractor()
        loader = NetSuiteCustomerLoader(self.session, batch_size=settings.default_batch_size)

        # Extract data
        if mode == "incremental":
            checkpoint_str = self._get_checkpoint(job)
            if checkpoint_str:
                checkpoint_dt = datetime.fromisoformat(checkpoint_str)
                records = extractor.extract_incremental(checkpoint_dt)
            else:
                logger.warning("No checkpoint found for incremental run, performing full load")
                records = extractor.extract_full()
        else:
            records = extractor.extract_full()

        # Load data
        load_stats = loader.load(records)

        # Update checkpoint
        if mode == "incremental" and records:
            latest_timestamp = datetime.utcnow().isoformat()
            self._update_checkpoint(job, job_run, latest_timestamp)

        return {
            "records_extracted": len(records),
            **load_stats,
        }

    def _run_github_repos(self, job: ETLJob, job_run: ETLJobRun, mode: str) -> Dict[str, int]:
        """Run GitHub repositories pipeline.

        Args:
            job: ETL job
            job_run: Job run
            mode: Run mode

        Returns:
            Execution statistics
        """
        extractor = GitHubRepositoryExtractor()
        loader = GitHubRepositoryLoader(self.session, batch_size=settings.default_batch_size)

        # Extract data
        if mode == "incremental":
            checkpoint_str = self._get_checkpoint(job)
            if checkpoint_str:
                checkpoint_dt = datetime.fromisoformat(checkpoint_str)
                records = extractor.extract_incremental(checkpoint_dt)
            else:
                logger.warning("No checkpoint found for incremental run, performing full load")
                records = extractor.extract_full()
        else:
            records = extractor.extract_full()

        # Load data
        load_stats = loader.load(records)

        # Update checkpoint
        if mode == "incremental" and records:
            latest_timestamp = datetime.utcnow().isoformat()
            self._update_checkpoint(job, job_run, latest_timestamp)

        return {
            "records_extracted": len(records),
            **load_stats,
        }

    def _run_github_commits(self, job: ETLJob, job_run: ETLJobRun, mode: str) -> Dict[str, int]:
        """Run GitHub commits pipeline.

        Args:
            job: ETL job
            job_run: Job run
            mode: Run mode

        Returns:
            Execution statistics
        """
        # First, get repositories to fetch commits for
        repo_extractor = GitHubRepositoryExtractor()
        commit_extractor = GitHubCommitExtractor()
        loader = GitHubCommitLoader(self.session, batch_size=settings.default_batch_size)

        # Get recent repos (incremental mode only makes sense)
        checkpoint_str = self._get_checkpoint(job)
        checkpoint_dt = datetime.fromisoformat(checkpoint_str) if checkpoint_str else None

        if checkpoint_dt:
            repos = repo_extractor.extract_incremental(checkpoint_dt, limit=10)
        else:
            repos = repo_extractor.extract_full(limit=10)

        # Extract commits for each repo
        records = commit_extractor.extract_for_repositories(repos, since=checkpoint_dt)

        # Load data
        load_stats = loader.load(records)

        # Update checkpoint
        if records:
            latest_timestamp = datetime.utcnow().isoformat()
            self._update_checkpoint(job, job_run, latest_timestamp)

        return {
            "records_extracted": len(records),
            **load_stats,
        }
