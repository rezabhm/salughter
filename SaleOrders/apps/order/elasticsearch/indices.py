# apps/order/elasticsearch/indices.py
"""
Centralized Elasticsearch index mappings for the Order module in SaleOrders service.
Single Source of Truth — all index creation and search utilities must import from here.
"""

from __future__ import annotations
from typing import Final, Dict, Any
from django.conf import settings

PERSIAN_ANALYZER: Final[str] = "persian" if getattr(settings, "USE_PERSIAN_ANALYZER", False) else "standard"
KEYWORD_MAX_LENGTH: Final[int] = 256


order_index_mappings: Final[Dict[str, Any]] = {
    "dynamic": "strict",
    "properties": {
        "order_number": {"type": "keyword"},
        "customer_name": {
            "type": "text",
            "analyzer": PERSIAN_ANALYZER,
            "fields": {"keyword": {"type": "keyword", "ignore_above": KEYWORD_MAX_LENGTH}}
        },
        "customer_phone": {"type": "keyword"},
        "total_amount": {"type": "long"},
        "status": {"type": "keyword"},  # draft, confirmed, delivered, cancelled
        "order_date": {"type": "date"},
        "delivery_date": {"type": "date", "null_value": None},
        "delivery_address": {"type": "text", "analyzer": PERSIAN_ANALYZER},
        "notes": {"type": "text", "analyzer": PERSIAN_ANALYZER},
        "created_at": {"type": "date"},
        "updated_at": {"type": "date", "null_value": None},
        "created_by": {"type": "keyword"},
    }
}

order_item_index_mappings: Final[Dict[str, Any]] = {
    "dynamic": "strict",
    "properties": {
        "order_id": {"type": "keyword"},
        "product_name": {
            "type": "text",
            "analyzer": PERSIAN_ANALYZER,
            "fields": {"keyword": {"type": "keyword", "ignore_above": KEYWORD_MAX_LENGTH}}
        },
        "product_code": {"type": "keyword"},
        "quantity": {"type": "float"},
        "unit_price": {"type": "long"},
        "total_price": {"type": "long"},
        "unit": {"type": "keyword"},
        "created_at": {"type": "date"},
        "updated_at": {"type": "date", "null_value": None},
    }
}