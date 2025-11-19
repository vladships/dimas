"""GitHub repositories data model."""
from sqlalchemy import Column, Integer, String, DateTime, Boolean, BigInteger, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from app.db.base import Base


class GitHubRepository(Base):
    """GitHub repository records."""

    __tablename__ = "github_repositories"

    id = Column(Integer, primary_key=True, index=True)
    repo_id = Column(BigInteger, unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    full_name = Column(String(512), nullable=False, index=True)

    # Owner information
    owner_login = Column(String(255), nullable=True, index=True)
    owner_type = Column(String(50), nullable=True)  # User, Organization

    # Repository details
    description = Column(Text, nullable=True)
    url = Column(String(512), nullable=True)
    html_url = Column(String(512), nullable=True)
    homepage = Column(String(512), nullable=True)
    language = Column(String(100), nullable=True, index=True)

    # Visibility and status
    private = Column(Boolean, default=False)
    fork = Column(Boolean, default=False)
    archived = Column(Boolean, default=False)
    disabled = Column(Boolean, default=False)

    # Statistics
    stars_count = Column(Integer, default=0)
    watchers_count = Column(Integer, default=0)
    forks_count = Column(Integer, default=0)
    open_issues_count = Column(Integer, default=0)
    size_kb = Column(BigInteger, default=0)

    # Dates
    created_at = Column(DateTime(timezone=True), nullable=True)
    updated_at = Column(DateTime(timezone=True), nullable=True, index=True)
    pushed_at = Column(DateTime(timezone=True), nullable=True)

    # Topics and metadata
    topics = Column(JSONB, nullable=True)
    attributes = Column(JSONB, nullable=True)

    # ETL metadata
    etl_created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    etl_updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    def __repr__(self) -> str:
        return f"<GitHubRepository(id={self.repo_id}, name='{self.full_name}')>"
