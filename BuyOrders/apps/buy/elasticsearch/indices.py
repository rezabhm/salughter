# apps/buy/elasticsearch/indices.py
"""
Centralized Elasticsearch index mappings for the BuyOrders (Production Order) module.

This is the **Single Source of Truth** for all Elasticsearch index schemas used in the
BuyOrders service. All index creation, reindexing, and search utilities must import
mappings from this file to ensure consistency and prevent schema drift.

Features:
- Type-safe, well-documented, and production-ready
- Follows SOLID (Single Responsibility + Open/Closed)
- Supports Persian text search via configurable analyzer
- Optimized for full-text search with boosting and exact matching
- Includes common metadata fields (created_at, updated_at)
- Uses `dynamic: strict` for schema enforcement in production

Imported by:
- start_elasticsearch_indexes.py
- Search utilities and signal handlers
- Management commands (reindex, validate_schema, etc.)
"""

from __future__ import annotations

from typing import Final, Dict, Any
from django.conf import settings


# ──────────────────────── Configuration Constants ────────────────────────
PERSIAN_ANALYZER: Final[str] = "persian" if getattr(settings, "USE_PERSIAN_ANALYZER", False) else "standard"
KEYWORD_MAX_LENGTH: Final[int] = 256
DEFAULT_BOOST_CAR: Final[float] = 3.0      # Car plate is highly identifying
DEFAULT_BOOST_DRIVER: Final[float] = 2.0   # Driver name is important
DEFAULT_BOOST_PRODUCT: Final[float] = 1.5


# ───────────────────── Production Order Index Mapping ─────────────────────
production_order_index_mappings: Final[Dict[str, Any]] = {

        "dynamic": "strict",
        "properties": {
            "car": {
                "type": "text",
                "analyzer": "standard",
                "fields": {"keyword": {"type": "keyword", "ignore_above": KEYWORD_MAX_LENGTH}}
            },
            "driver": {
                "type": "text",
                "analyzer": PERSIAN_ANALYZER,
                "fields": {"keyword": {"type": "keyword", "ignore_above": KEYWORD_MAX_LENGTH}}
            },
            "agriculture": {
                "type": "text",
                "analyzer": PERSIAN_ANALYZER,
                "fields": {"keyword": {"type": "keyword", "ignore_above": KEYWORD_MAX_LENGTH}}
            },
            "product": {
                "type": "text",
                "analyzer": PERSIAN_ANALYZER,
                "fields": {"keyword": {"type": "keyword", "ignore_above": KEYWORD_MAX_LENGTH}}
            },
            "product_owner": {
                "type": "text",
                "analyzer": PERSIAN_ANALYZER,
                "fields": {"keyword": {"type": "keyword", "ignore_above": KEYWORD_MAX_LENGTH}}
            },
            "created_at": {"type": "date", "format": "strict_date_optional_time||epoch_millis"},
            "updated_at": {"type": "date"},
            "status": {"type": "keyword"},
            "order_number": {"type": "keyword"},
            "load_weight": {"type": "float", "null_value": 0.0},
            "destination": {"type": "text", "analyzer": PERSIAN_ANALYZER},
        }
    }
