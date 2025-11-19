"""NetSuite REST API client with OAuth 1.0a authentication."""
import time
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import requests
from requests_oauthlib import OAuth1
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from app.core.config import settings

logger = logging.getLogger(__name__)


class NetSuiteClient:
    """NetSuite REST API client with authentication and retry logic."""

    def __init__(
        self,
        account_id: Optional[str] = None,
        consumer_key: Optional[str] = None,
        consumer_secret: Optional[str] = None,
        token_key: Optional[str] = None,
        token_secret: Optional[str] = None,
        base_url: Optional[str] = None,
    ):
        """Initialize NetSuite client.

        Args:
            account_id: NetSuite account ID
            consumer_key: OAuth consumer key
            consumer_secret: OAuth consumer secret
            token_key: OAuth token key
            token_secret: OAuth token secret
            base_url: NetSuite REST API base URL
        """
        self.account_id = account_id or settings.netsuite_account_id
        self.consumer_key = consumer_key or settings.netsuite_consumer_key
        self.consumer_secret = consumer_secret or settings.netsuite_consumer_secret
        self.token_key = token_key or settings.netsuite_token_key
        self.token_secret = token_secret or settings.netsuite_token_secret
        self.base_url = (base_url or settings.netsuite_base_url).rstrip("/")

        # Set up OAuth1 authentication
        self.auth = OAuth1(
            client_key=self.consumer_key,
            client_secret=self.consumer_secret,
            resource_owner_key=self.token_key,
            resource_owner_secret=self.token_secret,
            realm=self.account_id,
            signature_method="HMAC-SHA256",
        )

        # Configure session with retry logic
        self.session = self._create_session()

    def _create_session(self) -> requests.Session:
        """Create requests session with retry logic."""
        session = requests.Session()

        # Configure retries
        retry_strategy = Retry(
            total=settings.max_retries,
            backoff_factor=settings.retry_backoff_factor,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET", "POST"],
        )

        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)

        return session

    def _make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        json_data: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Make authenticated request to NetSuite API.

        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint path
            params: Query parameters
            json_data: JSON request body

        Returns:
            Response data as dictionary

        Raises:
            requests.RequestException: On request failure
        """
        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

        try:
            response = self.session.request(
                method=method,
                url=url,
                auth=self.auth,
                headers=headers,
                params=params,
                json=json_data,
                timeout=settings.request_timeout,
            )

            response.raise_for_status()
            return response.json()

        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP error calling NetSuite API: {e}")
            logger.error(f"Response: {e.response.text if e.response else 'No response'}")
            raise
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error calling NetSuite API: {e}")
            raise

    def get_paginated(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        limit: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """Fetch paginated results from NetSuite API.

        Args:
            endpoint: API endpoint path
            params: Query parameters
            limit: Maximum number of records to fetch (None for all)

        Returns:
            List of records
        """
        all_records = []
        offset = 0
        page_size = min(settings.default_batch_size, limit) if limit else settings.default_batch_size

        params = params or {}

        while True:
            params["limit"] = page_size
            params["offset"] = offset

            logger.info(f"Fetching NetSuite {endpoint} - offset: {offset}, limit: {page_size}")

            try:
                response = self._make_request("GET", endpoint, params=params)

                # Extract items from response (adjust based on actual API structure)
                items = response.get("items", []) or response.get("data", [])

                if not items:
                    break

                all_records.extend(items)

                # Check if we've reached the limit
                if limit and len(all_records) >= limit:
                    all_records = all_records[:limit]
                    break

                # Check if there are more pages
                total_count = response.get("totalResults", response.get("count", 0))
                if not total_count or offset + len(items) >= total_count:
                    break

                offset += len(items)

                # Rate limiting delay
                time.sleep(settings.rate_limit_delay)

            except Exception as e:
                logger.error(f"Error fetching page at offset {offset}: {e}")
                raise

        logger.info(f"Fetched {len(all_records)} total records from {endpoint}")
        return all_records

    def get_transactions(
        self,
        last_modified_date: Optional[datetime] = None,
        limit: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """Fetch transactions from NetSuite.

        Args:
            last_modified_date: Filter for incremental sync
            limit: Maximum number of records

        Returns:
            List of transaction records
        """
        params = {}

        if last_modified_date:
            # Format date for NetSuite API (adjust format as needed)
            params["lastModifiedDate"] = last_modified_date.isoformat()
            params["q"] = f"lastModifiedDate AFTER {last_modified_date.isoformat()}"

        # Using example endpoint - adjust to actual NetSuite REST API structure
        endpoint = "/services/rest/record/v1/transaction"

        return self.get_paginated(endpoint, params=params, limit=limit)

    def get_customers(
        self,
        last_modified_date: Optional[datetime] = None,
        limit: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """Fetch customers from NetSuite.

        Args:
            last_modified_date: Filter for incremental sync
            limit: Maximum number of records

        Returns:
            List of customer records
        """
        params = {}

        if last_modified_date:
            params["lastModifiedDate"] = last_modified_date.isoformat()
            params["q"] = f"lastModifiedDate AFTER {last_modified_date.isoformat()}"

        # Using example endpoint - adjust to actual NetSuite REST API structure
        endpoint = "/services/rest/record/v1/customer"

        return self.get_paginated(endpoint, params=params, limit=limit)
