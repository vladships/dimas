"""NetSuite transactions data model."""
from sqlalchemy import Column, Integer, String, DateTime, Numeric, Text, Index
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from app.db.base import Base


class NetSuiteTransaction(Base):
    """NetSuite transaction records."""

    __tablename__ = "netsuite_transactions"

    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(String(100), unique=True, nullable=False, index=True)
    transaction_type = Column(String(100), nullable=True)
    transaction_number = Column(String(100), nullable=True)

    # Customer information
    customer_id = Column(String(100), nullable=True, index=True)
    customer_name = Column(String(255), nullable=True)

    # Transaction details
    status = Column(String(100), nullable=True)
    currency = Column(String(10), nullable=True)
    amount = Column(Numeric(15, 2), nullable=True)
    tax_amount = Column(Numeric(15, 2), nullable=True)
    total_amount = Column(Numeric(15, 2), nullable=True)

    # Dates
    transaction_date = Column(DateTime(timezone=True), nullable=True, index=True)
    due_date = Column(DateTime(timezone=True), nullable=True)
    last_modified_date = Column(DateTime(timezone=True), nullable=True, index=True)

    # Flexible attributes stored as JSONB
    attributes = Column(JSONB, nullable=True)

    # ETL metadata
    etl_created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    etl_updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    __table_args__ = (
        Index("idx_netsuite_transactions_date", "transaction_date"),
        Index("idx_netsuite_transactions_modified", "last_modified_date"),
    )

    def __repr__(self) -> str:
        return f"<NetSuiteTransaction(id='{self.transaction_id}', type='{self.transaction_type}')>"
