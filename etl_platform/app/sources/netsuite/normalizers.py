"""Data normalization functions for NetSuite records."""
from typing import Dict, Any, Optional
from datetime import datetime
from decimal import Decimal


def safe_get(data: Dict[str, Any], key: str, default: Any = None) -> Any:
    """Safely get value from dictionary."""
    return data.get(key, default)


def parse_datetime(value: Any) -> Optional[datetime]:
    """Parse datetime from various formats."""
    if not value:
        return None

    if isinstance(value, datetime):
        return value

    if isinstance(value, str):
        # Try common ISO formats
        for fmt in ["%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"]:
            try:
                return datetime.strptime(value, fmt)
            except ValueError:
                continue

    return None


def parse_decimal(value: Any) -> Optional[Decimal]:
    """Parse decimal value."""
    if value is None or value == "":
        return None

    try:
        return Decimal(str(value))
    except Exception:
        return None


def normalize_transaction(raw: Dict[str, Any]) -> Dict[str, Any]:
    """Normalize NetSuite transaction record.

    Args:
        raw: Raw transaction data from NetSuite API

    Returns:
        Normalized transaction dictionary
    """
    # Extract core fields (adjust field names based on actual API response)
    normalized = {
        "transaction_id": str(safe_get(raw, "id") or safe_get(raw, "tranId")),
        "transaction_type": safe_get(raw, "type") or safe_get(raw, "tranType"),
        "transaction_number": safe_get(raw, "tranNum") or safe_get(raw, "docNumber"),
        "customer_id": str(safe_get(raw, "entity", {}).get("id") or safe_get(raw, "customerId", "")),
        "customer_name": safe_get(raw, "entity", {}).get("refName") or safe_get(raw, "customerName"),
        "status": safe_get(raw, "status", {}).get("refName") or safe_get(raw, "status"),
        "currency": safe_get(raw, "currency", {}).get("refName") or safe_get(raw, "currency"),
        "amount": parse_decimal(safe_get(raw, "amount")),
        "tax_amount": parse_decimal(safe_get(raw, "taxTotal") or safe_get(raw, "taxAmount")),
        "total_amount": parse_decimal(safe_get(raw, "total") or safe_get(raw, "totalAmount")),
        "transaction_date": parse_datetime(safe_get(raw, "tranDate") or safe_get(raw, "transactionDate")),
        "due_date": parse_datetime(safe_get(raw, "dueDate")),
        "last_modified_date": parse_datetime(safe_get(raw, "lastModifiedDate")),
    }

    # Store remaining fields as flexible attributes
    excluded_keys = set(normalized.keys())
    attributes = {k: v for k, v in raw.items() if k not in excluded_keys}
    normalized["attributes"] = attributes if attributes else None

    return normalized


def normalize_customer(raw: Dict[str, Any]) -> Dict[str, Any]:
    """Normalize NetSuite customer record.

    Args:
        raw: Raw customer data from NetSuite API

    Returns:
        Normalized customer dictionary
    """
    # Extract core fields
    normalized = {
        "customer_id": str(safe_get(raw, "id") or safe_get(raw, "entityId")),
        "company_name": safe_get(raw, "companyName") or safe_get(raw, "company"),
        "first_name": safe_get(raw, "firstName"),
        "last_name": safe_get(raw, "lastName"),
        "email": safe_get(raw, "email"),
        "phone": safe_get(raw, "phone"),
        "address_line1": safe_get(raw, "defaultAddress", {}).get("addr1") or safe_get(raw, "addressLine1"),
        "address_line2": safe_get(raw, "defaultAddress", {}).get("addr2") or safe_get(raw, "addressLine2"),
        "city": safe_get(raw, "defaultAddress", {}).get("city") or safe_get(raw, "city"),
        "state": safe_get(raw, "defaultAddress", {}).get("state") or safe_get(raw, "state"),
        "postal_code": safe_get(raw, "defaultAddress", {}).get("zip") or safe_get(raw, "postalCode"),
        "country": safe_get(raw, "defaultAddress", {}).get("country") or safe_get(raw, "country"),
        "is_active": safe_get(raw, "isInactive", True) is False,  # NetSuite uses isInactive
        "status": safe_get(raw, "entityStatus", {}).get("refName") or safe_get(raw, "status"),
        "created_date": parse_datetime(safe_get(raw, "dateCreated")),
        "last_modified_date": parse_datetime(safe_get(raw, "lastModifiedDate")),
    }

    # Store remaining fields as flexible attributes
    excluded_keys = set(normalized.keys())
    attributes = {k: v for k, v in raw.items() if k not in excluded_keys}
    normalized["attributes"] = attributes if attributes else None

    return normalized
