# apps/warehouse/elasticsearch/indices.py
"""
Centralized Elasticsearch index mappings for the WarehouseManagement module.
Single Source of Truth — all index creation and search utilities must import from here.
"""

from __future__ import annotations
from typing import Final, Dict, Any
from django.conf import settings

PERSIAN_ANALYZER: Final[str] = "persian" if getattr(settings, "USE_PERSIAN_ANALYZER", False) else "standard"
KEYWORD_MAX_LENGTH: Final[int] = 256


warehouse_index_mappings: Final[Dict[str, Any]] = {
    "dynamic": "strict",
    "properties": {
        "code": {"type": "keyword"},
        "name": {
            "type": "text",
            "analyzer": PERSIAN_ANALYZER,
            "fields": {"keyword": {"type": "keyword", "ignore_above": KEYWORD_MAX_LENGTH}}
        },
        "location": {"type": "text", "analyzer": PERSIAN_ANALYZER},
        "capacity": {"type": "float"},
        "current_occupancy": {"type": "float", "null_value": 0.0},
        "manager": {"type": "keyword"},
        "is_active": {"type": "boolean"},
        "created_at": {"type": "date"},
        "updated_at": {"type": "date", "null_value": None},
    }
}

inventory_index_mappings: Final[Dict[str, Any]] = {
    "dynamic": "strict",
    "properties": {
        "warehouse_id": {"type": "keyword"},
        "product_name": {
            "type": "text",
            "analyzer": PERSIAN_ANALYZER,
            "fields": {"keyword": {"type": "keyword", "ignore_above": KEYWORD_MAX_LENGTH}}
        },
        "product_code": {"type": "keyword"},
        "batch_number": {"type": "keyword"},
        "quantity": {"type": "float"},
        "unit": {"type": "keyword"},
        "expiry_date": {"type": "date", "null_value": None},
        "location_in_warehouse": {"type": "keyword"},
        "status": {"type": "keyword"},  # available, reserved, damaged
        "last_updated": {"type": "date"},
        "created_at": {"type": "date"},
    }
}

transaction_index_mappings: Final[Dict[str, Any]] = {
    "dynamic": "strict",
    "properties": {
        "transaction_id": {"type": "keyword"},
        "warehouse_id": {"type": "keyword"},
        "type": {"type": "keyword"},  # inbound, outbound, transfer, adjustment
        "product_name": {
            "type": "text",
            "analyzer": PERSIAN_ANALYZER,
            "fields": {"keyword": {"type": "keyword", "ignore_above": KEYWORD_MAX_LENGTH}}
        },
        "product_code": {"type": "keyword"},
        "quantity": {"type": "float"},
        "unit": {"type": "keyword"},
        "reference_number": {"type": "keyword"},  # e.g., purchase_order, sale_order
        "transaction_date": {"type": "date"},
        "performed_by": {"type": "keyword"},
        "notes": {"type": "text", "analyzer": PERSIAN_ANALYZER},
        "created_at": {"type": "date"},
    }
}