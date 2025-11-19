"""NetSuite data extractors with normalization."""
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

from app.sources.netsuite.client import NetSuiteClient
from app.sources.netsuite.normalizers import normalize_transaction, normalize_customer

logger = logging.getLogger(__name__)


class NetSuiteTransactionExtractor:
    """Extract and normalize NetSuite transaction data."""

    def __init__(self, client: Optional[NetSuiteClient] = None):
        """Initialize extractor.

        Args:
            client: NetSuite client instance (creates new if not provided)
        """
        self.client = client or NetSuiteClient()

    def extract_full(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """Extract all transactions (full load).

        Args:
            limit: Maximum number of records to fetch

        Returns:
            List of normalized transaction records
        """
        logger.info("Starting full extraction of NetSuite transactions")

        raw_transactions = self.client.get_transactions(limit=limit)
        normalized = [normalize_transaction(txn) for txn in raw_transactions]

        logger.info(f"Extracted and normalized {len(normalized)} transactions")
        return normalized

    def extract_incremental(
        self,
        last_modified_date: datetime,
        limit: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """Extract transactions modified since checkpoint (incremental load).

        Args:
            last_modified_date: Checkpoint timestamp
            limit: Maximum number of records to fetch

        Returns:
            List of normalized transaction records
        """
        logger.info(f"Starting incremental extraction of NetSuite transactions since {last_modified_date}")

        raw_transactions = self.client.get_transactions(
            last_modified_date=last_modified_date,
            limit=limit,
        )
        normalized = [normalize_transaction(txn) for txn in raw_transactions]

        logger.info(f"Extracted and normalized {len(normalized)} transactions")
        return normalized


class NetSuiteCustomerExtractor:
    """Extract and normalize NetSuite customer data."""

    def __init__(self, client: Optional[NetSuiteClient] = None):
        """Initialize extractor.

        Args:
            client: NetSuite client instance (creates new if not provided)
        """
        self.client = client or NetSuiteClient()

    def extract_full(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """Extract all customers (full load).

        Args:
            limit: Maximum number of records to fetch

        Returns:
            List of normalized customer records
        """
        logger.info("Starting full extraction of NetSuite customers")

        raw_customers = self.client.get_customers(limit=limit)
        normalized = [normalize_customer(cust) for cust in raw_customers]

        logger.info(f"Extracted and normalized {len(normalized)} customers")
        return normalized

    def extract_incremental(
        self,
        last_modified_date: datetime,
        limit: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """Extract customers modified since checkpoint (incremental load).

        Args:
            last_modified_date: Checkpoint timestamp
            limit: Maximum number of records to fetch

        Returns:
            List of normalized customer records
        """
        logger.info(f"Starting incremental extraction of NetSuite customers since {last_modified_date}")

        raw_customers = self.client.get_customers(
            last_modified_date=last_modified_date,
            limit=limit,
        )
        normalized = [normalize_customer(cust) for cust in raw_customers]

        logger.info(f"Extracted and normalized {len(normalized)} customers")
        return normalized
