"""Tests for PostgreSQL loader."""
import pytest

from app.sinks.postgres.loader import PostgresLoader
from app.models import NetSuiteTransaction


class TestPostgresLoader:
    """Tests for PostgresLoader class."""

    def test_get_primary_key_columns(self, db_session):
        """Test getting primary key columns."""
        loader = PostgresLoader(db_session)
        pk_cols = loader._get_primary_key_columns(NetSuiteTransaction)

        assert "id" in pk_cols
        assert len(pk_cols) == 1

    def test_load_data_empty(self, db_session):
        """Test loading empty dataset."""
        loader = PostgresLoader(db_session)

        stats = loader.load_data(
            model=NetSuiteTransaction,
            records=[],
            unique_columns=["transaction_id"],
        )

        assert stats["records_total"] == 0
        assert stats["records_inserted"] == 0

    def test_upsert_batch_basic(self, db_session):
        """Test basic upsert batch."""
        loader = PostgresLoader(db_session, batch_size=10)

        records = [
            {
                "transaction_id": "TXN-001",
                "transaction_type": "Invoice",
                "customer_name": "Acme Corp",
            },
            {
                "transaction_id": "TXN-002",
                "transaction_type": "Payment",
                "customer_name": "Tech Inc",
            },
        ]

        inserted, updated = loader.upsert_batch(
            model=NetSuiteTransaction,
            records=records,
            unique_columns=["transaction_id"],
        )

        # Verify records were inserted
        count = db_session.query(NetSuiteTransaction).count()
        assert count == 2

        # Verify data
        txn = db_session.query(NetSuiteTransaction).filter_by(transaction_id="TXN-001").first()
        assert txn is not None
        assert txn.transaction_type == "Invoice"
        assert txn.customer_name == "Acme Corp"
