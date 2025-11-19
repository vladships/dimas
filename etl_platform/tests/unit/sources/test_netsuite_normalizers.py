"""Tests for NetSuite normalizers."""
import pytest
from datetime import datetime
from decimal import Decimal

from app.sources.netsuite.normalizers import (
    normalize_transaction,
    normalize_customer,
    parse_datetime,
    parse_decimal,
)


class TestParseDateTime:
    """Tests for parse_datetime function."""

    def test_parse_iso_format(self):
        """Test parsing ISO format datetime."""
        result = parse_datetime("2024-01-15T10:30:00")
        assert isinstance(result, datetime)
        assert result.year == 2024
        assert result.month == 1
        assert result.day == 15

    def test_parse_iso_format_with_z(self):
        """Test parsing ISO format with Z suffix."""
        result = parse_datetime("2024-01-15T10:30:00Z")
        assert isinstance(result, datetime)

    def test_parse_none(self):
        """Test parsing None."""
        result = parse_datetime(None)
        assert result is None

    def test_parse_invalid(self):
        """Test parsing invalid datetime."""
        result = parse_datetime("invalid")
        assert result is None


class TestParseDecimal:
    """Tests for parse_decimal function."""

    def test_parse_string_number(self):
        """Test parsing string number."""
        result = parse_decimal("123.45")
        assert isinstance(result, Decimal)
        assert result == Decimal("123.45")

    def test_parse_none(self):
        """Test parsing None."""
        result = parse_decimal(None)
        assert result is None

    def test_parse_empty_string(self):
        """Test parsing empty string."""
        result = parse_decimal("")
        assert result is None


class TestNormalizeTransaction:
    """Tests for normalize_transaction function."""

    def test_normalize_basic_transaction(self):
        """Test normalizing a basic transaction."""
        raw = {
            "id": "12345",
            "type": "Invoice",
            "tranNum": "INV-001",
            "entity": {"id": "67890", "refName": "Acme Corp"},
            "amount": "1000.00",
            "status": {"refName": "Open"},
        }

        result = normalize_transaction(raw)

        assert result["transaction_id"] == "12345"
        assert result["transaction_type"] == "Invoice"
        assert result["transaction_number"] == "INV-001"
        assert result["customer_id"] == "67890"
        assert result["customer_name"] == "Acme Corp"
        assert result["amount"] == Decimal("1000.00")

    def test_normalize_with_missing_fields(self):
        """Test normalizing transaction with missing fields."""
        raw = {
            "id": "12345",
        }

        result = normalize_transaction(raw)

        assert result["transaction_id"] == "12345"
        assert result["transaction_type"] is None
        assert result["customer_id"] == ""


class TestNormalizeCustomer:
    """Tests for normalize_customer function."""

    def test_normalize_basic_customer(self):
        """Test normalizing a basic customer."""
        raw = {
            "id": "123",
            "companyName": "Acme Corp",
            "firstName": "John",
            "lastName": "Doe",
            "email": "john@acme.com",
        }

        result = normalize_customer(raw)

        assert result["customer_id"] == "123"
        assert result["company_name"] == "Acme Corp"
        assert result["first_name"] == "John"
        assert result["last_name"] == "Doe"
        assert result["email"] == "john@acme.com"

    def test_normalize_with_address(self):
        """Test normalizing customer with address."""
        raw = {
            "id": "123",
            "companyName": "Acme Corp",
            "defaultAddress": {
                "addr1": "123 Main St",
                "city": "San Francisco",
                "state": "CA",
                "zip": "94105",
            },
        }

        result = normalize_customer(raw)

        assert result["address_line1"] == "123 Main St"
        assert result["city"] == "San Francisco"
        assert result["state"] == "CA"
        assert result["postal_code"] == "94105"
