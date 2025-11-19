"""ETL job run tracking model."""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, BigInteger
from sqlalchemy.sql import func
from app.db.base import Base


class ETLJobRun(Base):
    """Individual ETL job run execution tracking."""

    __tablename__ = "etl_job_runs"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("etl_jobs.id"), nullable=False, index=True)
    job_name = Column(String(255), nullable=False, index=True)
    status = Column(String(50), nullable=False, index=True)  # pending, running, succeeded, failed
    mode = Column(String(50), nullable=False)  # full, incremental
    triggered_by = Column(String(100), nullable=True)  # api, scheduler, cli, manual

    # Execution metrics
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    duration_ms = Column(BigInteger, nullable=True)

    # Data metrics
    records_extracted = Column(Integer, default=0)
    records_inserted = Column(Integer, default=0)
    records_updated = Column(Integer, default=0)
    records_skipped = Column(Integer, default=0)
    records_failed = Column(Integer, default=0)

    # Error tracking
    error_message = Column(Text, nullable=True)
    error_details = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    def __repr__(self) -> str:
        return f"<ETLJobRun(id={self.id}, job='{self.job_name}', status='{self.status}')>"
