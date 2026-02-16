# apps/sale/elasticsearch/indices.py
"""
Centralized Elasticsearch index mappings for the Sale (Truck Loading) module.
"""

from __future__ import annotations
from typing import Final, Dict, Any
from django.conf import settings

PERSIAN_ANALYZER: Final[str] = "persian" if getattr(settings, "USE_PERSIAN_ANALYZER", False) else "standard"
KEYWORD_MAX_LENGTH: Final[int] = 256


truck_loading_index_mappings: Final[Dict[str, Any]] = {
    "dynamic": "strict",
    "properties": {
        "loading_number": {"type": "keyword"},
        "truck_plate": {"type": "keyword"},
        "driver_name": {
            "type": "text",
            "analyzer": PERSIAN_ANALYZER,
            "fields": {"keyword": {"type": "keyword", "ignore_above": KEYWORD_MAX_LENGTH}}
        },
        "driver_phone": {"type": "keyword"},
        "destination": {"type": "text", "analyzer": PERSIAN_ANALYZER},
        "loading_date": {"type": "date"},
        "status": {"type": "keyword"},  # loading, in_transit, delivered, returned
        "total_weight": {"type": "float"},
        "notes": {"type": "text", "analyzer": PERSIAN_ANALYZER},
        "created_at": {"type": "date"},
        "updated_at": {"type": "date"},
        "created_by": {"type": "keyword"},
    }
}

loaded_product_index_mappings: Final[Dict[str, Any]] = {
    "dynamic": "strict",
    "properties": {
        "loading_id": {"type": "keyword"},
        "order_id": {"type": "keyword"},
        "customer_name": {
            "type": "text",
            "analyzer": PERSIAN_ANALYZER,
            "fields": {"keyword": {"type": "keyword", "ignore_above": KEYWORD_MAX_LENGTH}}
        },
        "total_weight": {"type": "float"},
        "package_count": {"type": "integer"},
        "created_at": {"type": "date"},
    }
}

loaded_product_item_index_mappings: Final[Dict[str, Any]] = {
    "dynamic": "strict",
    "properties": {
        "loaded_product_id": {"type": "keyword"},
        "product_name": {
            "type": "text",
            "analyzer": PERSIAN_ANALYZER,
            "fields": {"keyword": {"type": "keyword", "ignore_above": KEYWORD_MAX_LENGTH}}
        },
        "quantity": {"type": "float"},
        "weight": {"type": "float"},
        "unit": {"type": "keyword"},
        "created_at": {"type": "date"},
    }
}