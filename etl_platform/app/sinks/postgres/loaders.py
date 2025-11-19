"""Specific loaders for each data source."""
import logging
from typing import List, Dict, Any
from sqlalchemy.orm import Session

from app.sinks.postgres.loader import PostgresLoader
from app.models import (
    NetSuiteTransaction,
    NetSuiteCustomer,
    GitHubRepository,
    GitHubCommit,
)

logger = logging.getLogger(__name__)


class NetSuiteTransactionLoader:
    """Loader for NetSuite transaction data."""

    def __init__(self, session: Session, batch_size: int = 1000):
        """Initialize loader.

        Args:
            session: Database session
            batch_size: Batch size for loading
        """
        self.loader = PostgresLoader(session, batch_size)

    def load(self, records: List[Dict[str, Any]]) -> Dict[str, int]:
        """Load NetSuite transaction records.

        Args:
            records: List of normalized transaction records

        Returns:
            Loading statistics
        """
        return self.loader.load_data(
            model=NetSuiteTransaction,
            records=records,
            unique_columns=["transaction_id"],
        )


class NetSuiteCustomerLoader:
    """Loader for NetSuite customer data."""

    def __init__(self, session: Session, batch_size: int = 1000):
        """Initialize loader.

        Args:
            session: Database session
            batch_size: Batch size for loading
        """
        self.loader = PostgresLoader(session, batch_size)

    def load(self, records: List[Dict[str, Any]]) -> Dict[str, int]:
        """Load NetSuite customer records.

        Args:
            records: List of normalized customer records

        Returns:
            Loading statistics
        """
        return self.loader.load_data(
            model=NetSuiteCustomer,
            records=records,
            unique_columns=["customer_id"],
        )


class GitHubRepositoryLoader:
    """Loader for GitHub repository data."""

    def __init__(self, session: Session, batch_size: int = 1000):
        """Initialize loader.

        Args:
            session: Database session
            batch_size: Batch size for loading
        """
        self.loader = PostgresLoader(session, batch_size)

    def load(self, records: List[Dict[str, Any]]) -> Dict[str, int]:
        """Load GitHub repository records.

        Args:
            records: List of normalized repository records

        Returns:
            Loading statistics
        """
        return self.loader.load_data(
            model=GitHubRepository,
            records=records,
            unique_columns=["repo_id"],
        )


class GitHubCommitLoader:
    """Loader for GitHub commit data."""

    def __init__(self, session: Session, batch_size: int = 1000):
        """Initialize loader.

        Args:
            session: Database session
            batch_size: Batch size for loading
        """
        self.loader = PostgresLoader(session, batch_size)

    def load(self, records: List[Dict[str, Any]]) -> Dict[str, int]:
        """Load GitHub commit records.

        Args:
            records: List of normalized commit records

        Returns:
            Loading statistics
        """
        return self.loader.load_data(
            model=GitHubCommit,
            records=records,
            unique_columns=["repo_id", "commit_sha"],
        )
