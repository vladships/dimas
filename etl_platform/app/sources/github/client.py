"""GitHub REST API client with rate limiting."""
import time
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from app.core.config import settings

logger = logging.getLogger(__name__)


class GitHubClient:
    """GitHub REST API client with authentication and rate limiting."""

    def __init__(self, token: Optional[str] = None):
        """Initialize GitHub client.

        Args:
            token: GitHub personal access token
        """
        self.token = token or settings.github_token
        self.base_url = "https://api.github.com"
        self.session = self._create_session()

        # Rate limiting tracking
        self.rate_limit_remaining = None
        self.rate_limit_reset = None

    def _create_session(self) -> requests.Session:
        """Create requests session with retry logic."""
        session = requests.Session()

        # Set authentication header
        session.headers.update({
            "Authorization": f"token {self.token}",
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "ETL-Platform/1.0",
        })

        # Configure retries
        retry_strategy = Retry(
            total=settings.max_retries,
            backoff_factor=settings.retry_backoff_factor,
            status_forcelist=[500, 502, 503, 504],
            allowed_methods=["GET"],
        )

        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)

        return session

    def _update_rate_limit(self, headers: Dict[str, str]) -> None:
        """Update rate limit information from response headers.

        Args:
            headers: Response headers
        """
        if "X-RateLimit-Remaining" in headers:
            self.rate_limit_remaining = int(headers["X-RateLimit-Remaining"])

        if "X-RateLimit-Reset" in headers:
            self.rate_limit_reset = int(headers["X-RateLimit-Reset"])

    def _check_rate_limit(self) -> None:
        """Check rate limit and wait if necessary."""
        if self.rate_limit_remaining is not None and self.rate_limit_remaining < 10:
            if self.rate_limit_reset:
                wait_time = max(0, self.rate_limit_reset - time.time())
                if wait_time > 0:
                    logger.warning(f"Rate limit low. Waiting {wait_time:.0f} seconds...")
                    time.sleep(wait_time + 1)

    def _make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Make authenticated request to GitHub API.

        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint path
            params: Query parameters

        Returns:
            Response data as dictionary

        Raises:
            requests.RequestException: On request failure
        """
        self._check_rate_limit()

        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        try:
            response = self.session.request(
                method=method,
                url=url,
                params=params,
                timeout=settings.request_timeout,
            )

            # Update rate limit info
            self._update_rate_limit(response.headers)

            # Handle rate limiting
            if response.status_code == 403 and "rate limit" in response.text.lower():
                reset_time = int(response.headers.get("X-RateLimit-Reset", time.time() + 60))
                wait_time = max(0, reset_time - time.time())
                logger.warning(f"Rate limited. Waiting {wait_time:.0f} seconds...")
                time.sleep(wait_time + 1)
                return self._make_request(method, endpoint, params)

            response.raise_for_status()
            return response.json()

        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP error calling GitHub API: {e}")
            logger.error(f"Response: {e.response.text if e.response else 'No response'}")
            raise
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error calling GitHub API: {e}")
            raise

    def get_paginated(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        limit: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """Fetch paginated results from GitHub API.

        Args:
            endpoint: API endpoint path
            params: Query parameters
            limit: Maximum number of records to fetch (None for all)

        Returns:
            List of records
        """
        all_records = []
        page = 1
        per_page = min(100, limit) if limit else 100  # GitHub max is 100

        params = params or {}
        params["per_page"] = per_page

        while True:
            params["page"] = page

            logger.info(f"Fetching GitHub {endpoint} - page: {page}, per_page: {per_page}")

            try:
                items = self._make_request("GET", endpoint, params=params)

                if not items:
                    break

                all_records.extend(items)

                # Check if we've reached the limit
                if limit and len(all_records) >= limit:
                    all_records = all_records[:limit]
                    break

                # Check if there are more pages
                if len(items) < per_page:
                    break

                page += 1

                # Rate limiting delay
                time.sleep(settings.rate_limit_delay)

            except Exception as e:
                logger.error(f"Error fetching page {page}: {e}")
                raise

        logger.info(f"Fetched {len(all_records)} total records from {endpoint}")
        return all_records

    def get_repositories(
        self,
        user: Optional[str] = None,
        org: Optional[str] = None,
        updated_since: Optional[datetime] = None,
        limit: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """Fetch repositories from GitHub.

        Args:
            user: GitHub username (default from config)
            org: GitHub organization (overrides user)
            updated_since: Filter for incremental sync
            limit: Maximum number of records

        Returns:
            List of repository records
        """
        if org:
            endpoint = f"orgs/{org}/repos"
        else:
            user = user or settings.github_user
            endpoint = f"users/{user}/repos"

        params = {
            "sort": "updated",
            "direction": "desc",
        }

        if updated_since:
            params["since"] = updated_since.isoformat()

        repos = self.get_paginated(endpoint, params=params, limit=limit)

        # Filter by updated_since if specified (since param doesn't work for all endpoints)
        if updated_since:
            repos = [
                repo for repo in repos
                if datetime.fromisoformat(repo["updated_at"].rstrip("Z")) > updated_since
            ]

        return repos

    def get_commits(
        self,
        repo_full_name: str,
        since: Optional[datetime] = None,
        limit: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """Fetch commits for a repository.

        Args:
            repo_full_name: Repository full name (owner/repo)
            since: Filter for incremental sync
            limit: Maximum number of records

        Returns:
            List of commit records
        """
        endpoint = f"repos/{repo_full_name}/commits"

        params = {}
        if since:
            params["since"] = since.isoformat()

        return self.get_paginated(endpoint, params=params, limit=limit)

    def get_commit_detail(self, repo_full_name: str, sha: str) -> Dict[str, Any]:
        """Get detailed commit information.

        Args:
            repo_full_name: Repository full name (owner/repo)
            sha: Commit SHA

        Returns:
            Detailed commit data
        """
        endpoint = f"repos/{repo_full_name}/commits/{sha}"
        return self._make_request("GET", endpoint)
