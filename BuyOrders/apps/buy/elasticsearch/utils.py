# apps/buy/elasticsearch/utils.py

"""
Professional, scalable, and production-ready Elasticsearch utilities for the Buy module.

Centralizes all Elasticsearch operations for ProductionOrder and related entities.
- Fully type-safe with detailed docstrings
- Robust nested field extraction
- Comprehensive logging and error resilience
- DRY principle with reusable safe helpers
- Advanced search with boosting, fuzziness, and highlighting support
- Ready for multi-index management across the entire Buy/Orders workflow
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from django.conf import settings

from utils.elasticsearch_utils import (
    create_index_if_not_exists,
    safe_index,
    safe_delete,
    safe_search,
    safe_exists,
    get_elasticsearch_client,
)

logger = logging.getLogger(__name__)

# ────────────────────── Index Constants ──────────────────────
INDEX_PRODUCTION_ORDER = "production_order"


# ────────────────────── Centralized Mappings (Recommended to move to indices.py) ──────────────────────
PRODUCTION_ORDER_MAPPINGS = {
    "settings": {
        "number_of_shards": 1,
        "number_of_replicas": 1,
        "analysis": {
            "analyzer": {
                "persian_analyzer": {
                    "type": "custom",
                    "tokenizer": "standard",
                    "filter": ["lowercase", "persian_normalization"],
                }
            }
        },
    },
    "mappings": {
        "properties": {
            "car": {
                "type": "text",
                "boost": 3.0,
                "analyzer": "standard",
                "fields": {"keyword": {"type": "keyword"}},
            },
            "driver": {
                "type": "text",
                "boost": 2.0,
                "analyzer": "persian_analyzer" if getattr(settings, "USE_PERSIAN_ANALYZER", True) else "standard",
                "fields": {"keyword": {"type": "keyword"}},
            },
            "agriculture": {
                "type": "text",
                "analyzer": "persian_analyzer" if getattr(settings, "USE_PERSIAN_ANALYZER", True) else "standard",
                "fields": {"keyword": {"type": "keyword"}},
            },
            "product": {
                "type": "text",
                "boost": 2.0,
                "analyzer": "persian_analyzer" if getattr(settings, "USE_PERSIAN_ANALYZER", True) else "standard",
                "fields": {"keyword": {"type": "keyword"}},
            },
            "product_owner": {
                "type": "text",
                "analyzer": "persian_analyzer" if getattr(settings, "USE_PERSIAN_ANALYZER", True) else "standard",
                "fields": {"keyword": {"type": "keyword"}},
            },
            "status": {"type": "keyword"},
            "quality": {"type": "text"},
            "required_weight": {"type": "float"},
            "weight": {"type": "integer"},
            "created_at": {"type": "date"},
        }
    },
}


# ────────────────────── Reusable Safe Extraction Helpers ──────────────────────
def _safe_get(data: Dict[str, Any], path: str, default: Any = "unknown") -> Any:
    """
    Safely extract a nested value using dot notation (e.g., 'car.car.postfix_number').
    Returns default if path doesn't exist or value is falsy.
    """
    try:
        value = data
        for key in path.split("."):
            value = value[key]
        return value if value else default
    except (KeyError, TypeError, IndexError, AttributeError):
        return default


def _build_car_plate(validated_data: Dict[str, Any]) -> str:
    """Construct full Iranian car plate from nested components."""
    try:
        car = validated_data["car"]["car"]
        plate = f"{car.get('prefix_number', '')}{car.get('alphabet', '')}{car.get('postfix_number', '')}-{car.get('city_code', '')}"
        return plate.strip() or "unknown"
    except Exception:
        return "unknown"


def _get_driver_name(validated_data: Dict[str, Any]) -> str:
    """Extract driver name from nested contact list."""
    return _safe_get(validated_data, "car.driver.contact.0.name", "unknown")


# ────────────────────── Production Order Specific Functions ──────────────────────
def create_index_production_order() -> None:
    """
    Ensure the 'production_order' index exists with optimized mappings.
    Idempotent and safe to call on startup.
    """
    create_index_if_not_exists(INDEX_PRODUCTION_ORDER, PRODUCTION_ORDER_MAPPINGS)
    logger.info(f"Elasticsearch index '{INDEX_PRODUCTION_ORDER}' ensured")


def index_product_order(validated_data: Dict[str, Any]) -> None:
    """
    Index a serialized ProductionOrder document in Elasticsearch.

    Extracts and flattens nested fields safely for optimal search performance.
    Skips indexing if no valid ID is present.
    """
    doc_id = str(validated_data.get("id"))
    if not doc_id or doc_id == "None":
        logger.warning("Attempted to index ProductionOrder without valid ID")
        return

    document: Dict[str, Any] = {
        "car": _build_car_plate(validated_data),
        "driver": _get_driver_name(validated_data),
        "agriculture": _safe_get(validated_data, "order_information.agriculture.name"),
        "product": _safe_get(validated_data, "order_information.product.name"),
        "product_owner": _safe_get(validated_data, "order_information.product_owner.contact.name"),
        "status": validated_data.get("status", "unknown"),
        "quality": validated_data.get("quality", ""),
        "required_weight": validated_data.get("required_weight", 0.0),
        "weight": validated_data.get("weight", 0),
        "created_at": validated_data.get("create", {}).get("date"),
    }

    safe_index(index=INDEX_PRODUCTION_ORDER, doc_id=doc_id, document=document)
    logger.debug(f"Successfully indexed ProductionOrder {doc_id} in Elasticsearch")


def delete_product_order(document_id: str) -> None:
    """
    Safely delete a ProductionOrder document from Elasticsearch by ID.
    """
    safe_delete(INDEX_PRODUCTION_ORDER, document_id)
    logger.debug(f"Deleted ProductionOrder {document_id} from Elasticsearch index")


def search_production_order(
    keyword: str,
    size: int = 50,
    highlight: bool = True,
) -> List[Dict[str, Any]]:
    """
    Advanced search for ProductionOrders with boosting, fuzziness, and optional highlighting.

    Args:
        keyword: Search query string
        size: Maximum number of results to return
        highlight: Whether to include highlighted snippets

    Returns:
        List of matching documents with optional highlight data
    """
    if not keyword.strip():
        logger.debug("Empty search keyword provided")
        return []

    query = {
        "multi_match": {
            "query": keyword,
            "fields": [
                "car^3",           # Highest priority: car plate
                "driver^2",
                "product^2",
                "agriculture",
                "product_owner",
            ],
            "type": "best_fields",
            "fuzziness": "AUTO",
            "prefix_length": 1,
        }
    }

    body: Dict[str, Any] = {"query": query, "size": size}

    if highlight:
        body["highlight"] = {
            "pre_tags": ["<strong>"],
            "post_tags": ["</strong>"],
            "fields": {
                "car": {},
                "driver": {},
                "product": {},
                "agriculture": {},
                "product_owner": {},
            },
        }

    results = safe_search(INDEX_PRODUCTION_ORDER, body)
    logger.debug(f"Elasticsearch search for '{keyword}' returned {len(results)} results")
    return results
