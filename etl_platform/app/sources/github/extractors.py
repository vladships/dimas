"""GitHub data extractors with normalization."""
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

from app.sources.github.client import GitHubClient
from app.sources.github.normalizers import normalize_repository, normalize_commit

logger = logging.getLogger(__name__)


class GitHubRepositoryExtractor:
    """Extract and normalize GitHub repository data."""

    def __init__(self, client: Optional[GitHubClient] = None):
        """Initialize extractor.

        Args:
            client: GitHub client instance (creates new if not provided)
        """
        self.client = client or GitHubClient()

    def extract_full(
        self,
        user: Optional[str] = None,
        org: Optional[str] = None,
        limit: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """Extract all repositories (full load).

        Args:
            user: GitHub username
            org: GitHub organization
            limit: Maximum number of records to fetch

        Returns:
            List of normalized repository records
        """
        logger.info(f"Starting full extraction of GitHub repositories for {org or user or 'default user'}")

        raw_repos = self.client.get_repositories(user=user, org=org, limit=limit)
        normalized = [normalize_repository(repo) for repo in raw_repos]

        logger.info(f"Extracted and normalized {len(normalized)} repositories")
        return normalized

    def extract_incremental(
        self,
        updated_since: datetime,
        user: Optional[str] = None,
        org: Optional[str] = None,
        limit: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """Extract repositories updated since checkpoint (incremental load).

        Args:
            updated_since: Checkpoint timestamp
            user: GitHub username
            org: GitHub organization
            limit: Maximum number of records to fetch

        Returns:
            List of normalized repository records
        """
        logger.info(f"Starting incremental extraction of GitHub repositories since {updated_since}")

        raw_repos = self.client.get_repositories(
            user=user,
            org=org,
            updated_since=updated_since,
            limit=limit,
        )
        normalized = [normalize_repository(repo) for repo in raw_repos]

        logger.info(f"Extracted and normalized {len(normalized)} repositories")
        return normalized


class GitHubCommitExtractor:
    """Extract and normalize GitHub commit data."""

    def __init__(self, client: Optional[GitHubClient] = None):
        """Initialize extractor.

        Args:
            client: GitHub client instance (creates new if not provided)
        """
        self.client = client or GitHubClient()

    def extract_for_repositories(
        self,
        repositories: List[Dict[str, Any]],
        since: Optional[datetime] = None,
        limit_per_repo: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """Extract commits for a list of repositories.

        Args:
            repositories: List of normalized repository records
            since: Filter for incremental sync
            limit_per_repo: Maximum commits per repository

        Returns:
            List of normalized commit records
        """
        all_commits = []

        for repo in repositories:
            repo_full_name = repo.get("full_name")
            repo_id = repo.get("repo_id")

            if not repo_full_name:
                logger.warning(f"Skipping repository without full_name: {repo}")
                continue

            logger.info(f"Fetching commits for {repo_full_name}")

            try:
                raw_commits = self.client.get_commits(
                    repo_full_name=repo_full_name,
                    since=since,
                    limit=limit_per_repo,
                )

                # Normalize commits with repository context
                for raw_commit in raw_commits:
                    normalized = normalize_commit(raw_commit, repo_id, repo_full_name)
                    all_commits.append(normalized)

            except Exception as e:
                logger.error(f"Error fetching commits for {repo_full_name}: {e}")
                # Continue with other repositories
                continue

        logger.info(f"Extracted and normalized {len(all_commits)} total commits")
        return all_commits

    def extract_full(
        self,
        repo_full_name: str,
        limit: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """Extract all commits for a single repository (full load).

        Args:
            repo_full_name: Repository full name (owner/repo)
            limit: Maximum number of records to fetch

        Returns:
            List of normalized commit records
        """
        logger.info(f"Starting full extraction of commits for {repo_full_name}")

        raw_commits = self.client.get_commits(repo_full_name=repo_full_name, limit=limit)

        # Note: repo_id would need to be fetched separately or provided
        normalized = [normalize_commit(commit, None, repo_full_name) for commit in raw_commits]

        logger.info(f"Extracted and normalized {len(normalized)} commits")
        return normalized

    def extract_incremental(
        self,
        repo_full_name: str,
        since: datetime,
        limit: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """Extract commits since checkpoint for a single repository (incremental load).

        Args:
            repo_full_name: Repository full name (owner/repo)
            since: Checkpoint timestamp
            limit: Maximum number of records to fetch

        Returns:
            List of normalized commit records
        """
        logger.info(f"Starting incremental extraction of commits for {repo_full_name} since {since}")

        raw_commits = self.client.get_commits(
            repo_full_name=repo_full_name,
            since=since,
            limit=limit,
        )

        normalized = [normalize_commit(commit, None, repo_full_name) for commit in raw_commits]

        logger.info(f"Extracted and normalized {len(normalized)} commits")
        return normalized
