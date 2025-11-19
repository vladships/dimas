"""PostgreSQL data loader with upsert capabilities."""
import logging
from typing import List, Dict, Any, Type, Tuple
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.inspection import inspect

from app.db.base import Base

logger = logging.getLogger(__name__)


class PostgresLoader:
    """Generic PostgreSQL data loader with batch upsert support."""

    def __init__(self, session: Session, batch_size: int = 1000):
        """Initialize loader.

        Args:
            session: SQLAlchemy database session
            batch_size: Number of records per batch
        """
        self.session = session
        self.batch_size = batch_size

    def _get_primary_key_columns(self, model: Type[Base]) -> List[str]:
        """Get primary key column names for a model.

        Args:
            model: SQLAlchemy model class

        Returns:
            List of primary key column names
        """
        mapper = inspect(model)
        return [key.name for key in mapper.primary_key]

    def _get_unique_columns(self, model: Type[Base]) -> List[str]:
        """Get unique constraint column names for a model.

        Args:
            model: SQLAlchemy model class

        Returns:
            List of unique column names (excluding primary key)
        """
        unique_cols = []

        # Check for unique indexes
        for col in model.__table__.columns:
            if col.unique and not col.primary_key:
                unique_cols.append(col.name)

        return unique_cols

    def upsert_batch(
        self,
        model: Type[Base],
        records: List[Dict[str, Any]],
        unique_columns: List[str],
    ) -> Tuple[int, int]:
        """Batch upsert records using PostgreSQL ON CONFLICT.

        Args:
            model: SQLAlchemy model class
            records: List of record dictionaries
            unique_columns: Columns to use for conflict detection

        Returns:
            Tuple of (inserted_count, updated_count)
        """
        if not records:
            return 0, 0

        inserted = 0
        updated = 0

        try:
            # Build insert statement with ON CONFLICT
            stmt = insert(model.__table__)

            # Determine update columns (all except the unique constraint columns)
            update_cols = {
                col.name: stmt.excluded[col.name]
                for col in model.__table__.columns
                if col.name not in unique_columns and not col.primary_key
            }

            # Add upsert clause
            stmt = stmt.on_conflict_do_update(
                index_elements=unique_columns,
                set_=update_cols,
            )

            # Execute batch
            result = self.session.execute(stmt, records)
            self.session.commit()

            # Estimate inserted vs updated (PostgreSQL doesn't provide this directly)
            # We'll consider it successful if no exception was raised
            inserted = len(records)  # Simplified - could be refined

            logger.info(f"Upserted {len(records)} records into {model.__tablename__}")

        except Exception as e:
            self.session.rollback()
            logger.error(f"Error upserting batch into {model.__tablename__}: {e}")
            raise

        return inserted, updated

    def load_data(
        self,
        model: Type[Base],
        records: List[Dict[str, Any]],
        unique_columns: List[str],
    ) -> Dict[str, int]:
        """Load data in batches with upsert.

        Args:
            model: SQLAlchemy model class
            records: List of record dictionaries
            unique_columns: Columns to use for conflict detection

        Returns:
            Dictionary with loading statistics
        """
        total_records = len(records)
        total_inserted = 0
        total_updated = 0
        total_failed = 0

        logger.info(f"Loading {total_records} records into {model.__tablename__}")

        # Process in batches
        for i in range(0, total_records, self.batch_size):
            batch = records[i:i + self.batch_size]
            batch_num = i // self.batch_size + 1
            total_batches = (total_records + self.batch_size - 1) // self.batch_size

            logger.info(f"Processing batch {batch_num}/{total_batches} ({len(batch)} records)")

            try:
                inserted, updated = self.upsert_batch(model, batch, unique_columns)
                total_inserted += inserted
                total_updated += updated

            except Exception as e:
                logger.error(f"Failed to load batch {batch_num}: {e}")
                total_failed += len(batch)
                # Continue with next batch

        stats = {
            "records_total": total_records,
            "records_inserted": total_inserted,
            "records_updated": total_updated,
            "records_failed": total_failed,
            "records_skipped": 0,
        }

        logger.info(f"Load complete. Stats: {stats}")
        return stats

    def simple_insert_batch(
        self,
        model: Type[Base],
        records: List[Dict[str, Any]],
    ) -> int:
        """Simple batch insert without upsert logic.

        Args:
            model: SQLAlchemy model class
            records: List of record dictionaries

        Returns:
            Number of inserted records
        """
        if not records:
            return 0

        try:
            self.session.bulk_insert_mappings(model, records)
            self.session.commit()
            logger.info(f"Inserted {len(records)} records into {model.__tablename__}")
            return len(records)

        except Exception as e:
            self.session.rollback()
            logger.error(f"Error inserting batch into {model.__tablename__}: {e}")
            raise
