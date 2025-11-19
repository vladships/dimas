"""ETL job metadata model."""
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text
from sqlalchemy.sql import func
from app.db.base import Base


class ETLJob(Base):
    """ETL job configuration and metadata."""

    __tablename__ = "etl_jobs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    source_type = Column(String(100), nullable=False)  # netsuite, github
    source_resource = Column(String(255), nullable=False)  # transactions, customers, repos, commits
    sink_table = Column(String(255), nullable=False)
    mode = Column(String(50), nullable=False)  # full, incremental
    schedule_cron = Column(String(100), nullable=True)  # Cron expression or NULL for manual
    enabled = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    def __repr__(self) -> str:
        return f"<ETLJob(name='{self.name}', source='{self.source_type}.{self.source_resource}')>"
