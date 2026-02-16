# apps/planning/elasticsearch/indices.py
"""
Centralized Elasticsearch index mappings for the Planning module.
Single Source of Truth — all index creation and search utilities must import from here.
"""

from __future__ import annotations
from typing import Final, Dict, Any
from django.conf import settings

PERSIAN_ANALYZER: Final[str] = "persian" if getattr(settings, "USE_PERSIAN_ANALYZER", False) else "standard"
KEYWORD_MAX_LENGTH: Final[int] = 256


planning_series_index_mappings: Final[Dict[str, Any]] = {
    "dynamic": "strict",
    "properties": {
        "series_number": {"type": "keyword"},
        "title": {"type": "text", "analyzer": PERSIAN_ANALYZER},
        "description": {"type": "text", "analyzer": PERSIAN_ANALYZER},
        "start_date": {"type": "date"},
        "end_date": {"type": "date", "null_value": None},
        "status": {"type": "keyword"},
        "created_at": {"type": "date"},
        "updated_at": {"type": "date", "null_value": None},
        "created_by": {"type": "keyword"},
    }
}

planning_series_cell_index_mappings: Final[Dict[str, Any]] = {
    "dynamic": "strict",
    "properties": {
        "series_id": {"type": "keyword"},
        "date": {"type": "date"},
        "shift": {"type": "keyword"},
        "product": {"type": "text", "analyzer": PERSIAN_ANALYZER},
        "planned_quantity": {"type": "float"},
        "actual_quantity": {"type": "float", "null_value": None},
        "line": {"type": "keyword"},
        "status": {"type": "keyword"},
        "notes": {"type": "text", "analyzer": PERSIAN_ANALYZER},
        "created_at": {"type": "date"},
        "updated_at": {"type": "date", "null_value": None},
    }
}