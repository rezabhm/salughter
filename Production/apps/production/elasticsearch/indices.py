# apps/production/elasticsearch/indices.py
"""
Centralized Elasticsearch index mappings for the Production module.
"""

from __future__ import annotations
from typing import Final, Dict, Any
from django.conf import settings

PERSIAN_ANALYZER: Final[str] = "persian" if getattr(settings, "USE_PERSIAN_ANALYZER", False) else "standard"
KEYWORD_MAX_LENGTH: Final[int] = 256


production_series_mappings: Final[Dict[str, Any]] = {
    "dynamic": "strict",
    "properties": {
        "series_number": {"type": "keyword"},
        "title": {"type": "text", "analyzer": PERSIAN_ANALYZER},
        "start_date": {"type": "date"},
        "end_date": {"type": "date", "null_value": None},
        "status": {"type": "keyword"},
        "created_at": {"type": "date"},
        "updated_at": {"type": "date"},
    }
}

import_product_mappings: Final[Dict[str, Any]] = {
    "dynamic": "strict",
    "properties": {
        "series_id": {"type": "keyword"},
        "product_name": {"type": "text", "analyzer": PERSIAN_ANALYZER},
        "quantity": {"type": "float"},
        "unit": {"type": "keyword"},
        "batch_number": {"type": "keyword"},
        "import_date": {"type": "date"},
        "created_at": {"type": "date"},
        "updated_at": {"type": "date"},
    }
}

import_product_from_warehouse_mappings: Final[Dict[str, Any]] = {
    "dynamic": "strict",
    "properties": {
        "series_id": {"type": "keyword"},
        "warehouse_item": {"type": "keyword"},
        "quantity": {"type": "float"},
        "transfer_date": {"type": "date"},
        "created_at": {"type": "date"},
    }
}

export_product_mappings: Final[Dict[str, Any]] = {
    "dynamic": "strict",
    "properties": {
        "series_id": {"type": "keyword"},
        "product_name": {"type": "text", "analyzer": PERSIAN_ANALYZER},
        "quantity": {"type": "float"},
        "customer": {"type": "text", "analyzer": PERSIAN_ANALYZER},
        "export_date": {"type": "date"},
        "created_at": {"type": "date"},
    }
}

return_product_mappings: Final[Dict[str, Any]] = {
    "dynamic": "strict",
    "properties": {
        "series_id": {"type": "keyword"},
        "product_name": {"type": "text", "analyzer": PERSIAN_ANALYZER},
        "quantity": {"type": "float"},
        "reason": {"type": "text", "analyzer": PERSIAN_ANALYZER},
        "return_date": {"type": "date"},
        "created_at": {"type": "date"},
    }
}