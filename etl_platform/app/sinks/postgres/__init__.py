"""PostgreSQL sink module."""
from .loader import PostgresLoader
from .loaders import (
    NetSuiteTransactionLoader,
    NetSuiteCustomerLoader,
    GitHubRepositoryLoader,
    GitHubCommitLoader,
)

__all__ = [
    "PostgresLoader",
    "NetSuiteTransactionLoader",
    "NetSuiteCustomerLoader",
    "GitHubRepositoryLoader",
    "GitHubCommitLoader",
]
