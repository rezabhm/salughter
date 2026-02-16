# apps/orders/elasticsearch/indices.py
"""
Centralized Elasticsearch index mappings for the Orders module.

This module serves as the single source of truth for all Elasticsearch index mappings
used in the Orders module. It is designed to be:
- Maintainable: Clear structure, type hints, and comprehensive documentation.
- Extensible: Easy to add new mappings without modifying existing ones (Open/Closed Principle).
- Reusable: Imported across initialization scripts, utilities, and tests.
- Production-ready: Includes all necessary fields, analyzers, and configurations.

Each mapping is carefully crafted to support:
- Efficient full-text search (text fields with appropriate analyzers).
- Exact matching and aggregations (keyword fields).
- Date-based queries and sorting (date fields).
- Language-specific requirements (e.g., Persian analyzer support).

Usage:
    Imported in `start_elasticsearch_indexes.py` for index initialization
    and in utility functions for consistent document indexing.

Standards:
    - Follows PEP 8 and PEP 257 for style and documentation.
    - Adheres to SOLID principles (Single Responsibility, Open/Closed).
    - Uses type hints for better IDE support and maintainability.
"""

from __future__ import annotations

from typing import Final, Dict, Any
from django.conf import settings

# ────────────────────────── Constants ──────────────────────────
# Centralized analyzer configuration for reusability
PERSIAN_ANALYZER: str = "persian" if getattr(settings, "USE_PERSIAN_ANALYZER", False) else "standard"
KEYWORD_IGNORE_ABOVE: int = 256  # Standard length limit for keyword fields


# ────────────────────── Bank Account Mapping ──────────────────────
bank_account_index_mappings: Final[Dict[str, Any]] = {
    "dynamic": "strict",  # Prevent unexpected fields for data integrity
    "properties": {
        "owner_name": {
            "type": "text",
            "fields": {"keyword": {"type": "keyword", "ignore_above": KEYWORD_IGNORE_ABOVE}},
            "analyzer": PERSIAN_ANALYZER,
        },
        "account_number": {"type": "keyword"},
        "bank_name": {
            "type": "text",
            "fields": {"keyword": {"type": "keyword", "ignore_above": KEYWORD_IGNORE_ABOVE}},
        },
        "created_at": {"type": "date"},
        "updated_at": {"type": "date", "null_value": None},
    },
}

# ──────────────────────── Seller Mapping ─────────────────────────
seller_index_mappings: Final[Dict[str, Any]] = {
    "dynamic": "strict",
    "properties": {
        "name": {
            "type": "text",
            "analyzer": PERSIAN_ANALYZER,
            "fields": {"keyword": {"type": "keyword", "ignore_above": KEYWORD_IGNORE_ABOVE}},
        },
        "national_id": {"type": "keyword"},
        "bank_account": {"type": "keyword"},  # References bank_account.account_number
        "phone": {"type": "keyword"},
        "address": {"type": "text", "analyzer": PERSIAN_ANALYZER},
        "created_at": {"type": "date"},
        "updated_at": {"type": "date", "null_value": None},
    },
}

# ─────────────────── Product Information Mapping ───────────────────
product_information_index_mappings: Final[Dict[str, Any]] = {
    "dynamic": "strict",
    "properties": {
        "product_name": {
            "type": "text",
            "analyzer": PERSIAN_ANALYZER,
            "fields": {"keyword": {"type": "keyword", "ignore_above": KEYWORD_IGNORE_ABOVE}},
        },
        "quantity": {"type": "integer"},
        "unit": {"type": "keyword"},
        "category": {"type": "keyword"},
        "description": {"type": "text", "analyzer": PERSIAN_ANALYZER},
        "created_at": {"type": "date"},
        "updated_at": {"type": "date", "null_value": None},
    },
}

# ───────────────────── Purchase Order Mapping ─────────────────────
purchase_order_index_mappings: Final[Dict[str, Any]] = {
    "dynamic": "strict",
    "properties": {
        "status": {"type": "keyword"},  # e.g., pending, completed, cancelled
        "product_name": {
            "type": "text",
            "analyzer": PERSIAN_ANALYZER,
            "fields": {"keyword": {"type": "keyword", "ignore_above": KEYWORD_IGNORE_ABOVE}},
        },
        "estimated_price": {"type": "long"},
        "final_price": {"type": "long"},
        "order_date": {"type": "date"},
        "delivery_date": {"type": "date", "null_value": None},
        "seller_name": {
            "type": "text",
            "fields": {"keyword": {"type": "keyword", "ignore_above": KEYWORD_IGNORE_ABOVE}},
        },
        "buyer_name": {
            "type": "text",
            "fields": {"keyword": {"type": "keyword", "ignore_above": KEYWORD_IGNORE_ABOVE}},
        },
        "created_at": {"type": "date"},
        "updated_at": {"type": "date", "null_value": None},
    },
}

# ─────────────────────── Invoice Mapping ─────────────────────────
invoice_index_mappings: Final[Dict[str, Any]] = {
    "dynamic": "strict",
    "properties": {
        "invoice_number": {"type": "keyword"},
        "title": {"type": "text", "analyzer": PERSIAN_ANALYZER},
        "description": {"type": "text", "analyzer": PERSIAN_ANALYZER},
        "seller_name": {
            "type": "text",
            "fields": {"keyword": {"type": "keyword", "ignore_above": KEYWORD_IGNORE_ABOVE}},
        },
        "buyer_name": {
            "type": "text",
            "fields": {"keyword": {"type": "keyword", "ignore_above": KEYWORD_IGNORE_ABOVE}},
        },
        "amount": {"type": "long"},
        "tax_amount": {"type": "long"},
        "total_amount": {"type": "long"},
        "issue_date": {"type": "date"},
        "due_date": {"type": "date", "null_value": None},
        "status": {"type": "keyword"},  # e.g., paid, pending, overdue
        "purchase_order_id": {"type": "keyword"},
        "created_at": {"type": "date"},
        "updated_at": {"type": "date", "null_value": None},
    },
}

# ─────────────────────── Payment Mapping ─────────────────────────
payment_index_mappings: Final[Dict[str, Any]] = {
    "dynamic": "strict",
    "properties": {
        "amount": {"type": "long"},
        "payment_type": {"type": "keyword"},  # e.g., cash, bank_transfer, cheque
        "from_account": {"type": "keyword"},  # References bank_account.account_number
        "to_account": {"type": "keyword"},    # References bank_account.account_number
        "payment_date": {"type": "date"},
        "status": {"type": "keyword"},  # e.g., success, failed, pending
        "reference_number": {"type": "keyword"},
        "invoice_id": {"type": "keyword"},
        "purchase_order_id": {"type": "keyword"},
        "description": {"type": "text", "analyzer": PERSIAN_ANALYZER},
        "created_at": {"type": "date"},
        "updated_at": {"type": "date", "null_value": None},
    },
}