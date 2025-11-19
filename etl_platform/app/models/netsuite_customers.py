"""NetSuite customers data model."""
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from app.db.base import Base


class NetSuiteCustomer(Base):
    """NetSuite customer records."""

    __tablename__ = "netsuite_customers"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(String(100), unique=True, nullable=False, index=True)
    company_name = Column(String(255), nullable=True)

    # Contact information
    first_name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=True)
    email = Column(String(255), nullable=True, index=True)
    phone = Column(String(50), nullable=True)

    # Address
    address_line1 = Column(String(255), nullable=True)
    address_line2 = Column(String(255), nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    postal_code = Column(String(20), nullable=True)
    country = Column(String(100), nullable=True)

    # Status
    is_active = Column(Boolean, default=True)
    status = Column(String(50), nullable=True)

    # Dates
    created_date = Column(DateTime(timezone=True), nullable=True)
    last_modified_date = Column(DateTime(timezone=True), nullable=True, index=True)

    # Flexible attributes
    attributes = Column(JSONB, nullable=True)

    # ETL metadata
    etl_created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    etl_updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    def __repr__(self) -> str:
        return f"<NetSuiteCustomer(id='{self.customer_id}', company='{self.company_name}')>"
