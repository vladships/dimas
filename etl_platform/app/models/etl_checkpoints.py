"""ETL checkpoint tracking for incremental loads."""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.sql import func
from app.db.base import Base


class ETLCheckpoint(Base):
    """Checkpoint tracking for incremental data synchronization."""

    __tablename__ = "etl_checkpoints"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("etl_jobs.id"), nullable=False, index=True)
    job_name = Column(String(255), nullable=False, index=True)

    # Checkpoint data
    checkpoint_type = Column(String(100), nullable=False)  # timestamp, cursor, page_token
    checkpoint_value = Column(Text, nullable=False)  # ISO timestamp, cursor value, etc.
    last_run_id = Column(Integer, ForeignKey("etl_job_runs.id"), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    def __repr__(self) -> str:
        return f"<ETLCheckpoint(job='{self.job_name}', type='{self.checkpoint_type}', value='{self.checkpoint_value}')>"
