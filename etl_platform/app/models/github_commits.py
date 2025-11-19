"""GitHub commits data model."""
from sqlalchemy import Column, Integer, String, DateTime, Text, BigInteger, Index
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from app.db.base import Base


class GitHubCommit(Base):
    """GitHub commit records."""

    __tablename__ = "github_commits"

    id = Column(Integer, primary_key=True, index=True)
    commit_sha = Column(String(40), nullable=False, index=True)
    repo_id = Column(BigInteger, nullable=False, index=True)
    repo_full_name = Column(String(512), nullable=False, index=True)

    # Commit details
    message = Column(Text, nullable=True)
    author_name = Column(String(255), nullable=True)
    author_email = Column(String(255), nullable=True)
    author_login = Column(String(255), nullable=True, index=True)
    committer_name = Column(String(255), nullable=True)
    committer_email = Column(String(255), nullable=True)

    # Stats
    additions = Column(Integer, default=0)
    deletions = Column(Integer, default=0)
    total_changes = Column(Integer, default=0)
    files_changed = Column(Integer, default=0)

    # Dates
    commit_date = Column(DateTime(timezone=True), nullable=True, index=True)
    author_date = Column(DateTime(timezone=True), nullable=True)

    # Parent commits
    parent_shas = Column(JSONB, nullable=True)

    # Additional metadata
    attributes = Column(JSONB, nullable=True)

    # ETL metadata
    etl_created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    etl_updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    __table_args__ = (
        Index("idx_github_commits_repo_sha", "repo_id", "commit_sha", unique=True),
        Index("idx_github_commits_date", "commit_date"),
    )

    def __repr__(self) -> str:
        return f"<GitHubCommit(sha='{self.commit_sha[:7]}', repo='{self.repo_full_name}')>"
