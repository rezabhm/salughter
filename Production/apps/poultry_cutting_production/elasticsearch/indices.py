# apps/poultry_cutting_production/elasticsearch/indices.py
"""
Centralized Elasticsearch index mappings for Poultry Cutting Production module.
"""

from __future__ import annotations
from typing import Final, Dict, Any
from django.conf import settings

PERSIAN_ANALYZER: Final[str] = "persian" if getattr(settings, "USE_PERSIAN_ANALYZER", False) else "standard"
KEYWORD_MAX_LENGTH: Final[int] = 256


poultry_cutting_production_series_mappings: Final[Dict[str, Any]] = {
    "dynamic": "strict",
    "properties": {
        "series_number": {"type": "keyword"},
        "title": {"type": "text", "analyzer": PERSIAN_ANALYZER},
        "shift": {"type": "keyword"},
        "line": {"type": "keyword"},
        "start_time": {"type": "date"},
        "end_time": {"type": "date", "null_value": None},
        "status": {"type": "keyword"},
        "created_at": {"type": "date"},
        "updated_at": {"type": "date"},
    }
}

poultry_cutting_import_product_mappings: Final[Dict[str, Any]] = {
    "dynamic": "strict",
    "properties": {
        "series_id": {"type": "keyword"},
        "product_type": {"type": "keyword"},
        "weight": {"type": "float"},
        "count": {"type": "integer"},
        "import_time": {"type": "date"},
        "created_at": {"type": "date"},
    }
}

poultry_cutting_export_product_mappings: Final[Dict[str, Any]] = {
    "dynamic": "strict",
    "properties": {
        "series_id": {"type": "keyword"},
        "cut_type": {"type": "keyword"},
        "weight": {"type": "float"},
        "count": {"type": "integer"},
        "export_time": {"type": "date"},
        "destination": {"type": "text", "analyzer": PERSIAN_ANALYZER},
        "created_at": {"type": "date"},
    }
}

poultry_cutting_return_product_mappings: Final[Dict[str, Any]] = {
    "dynamic": "strict",
    "properties": {
        "series_id": {"type": "keyword"},
        "cut_type": {"type": "keyword"},
        "weight": {"type": "float"},
        "reason": {"type": "text", "analyzer": PERSIAN_ANALYZER},
        "return_time": {"type": "date"},
        "created_at": {"type": "date"},
    }
}