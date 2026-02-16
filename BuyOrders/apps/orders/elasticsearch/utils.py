# apps/buy/elasticsearch/utils.py
"""
Professional Elasticsearch utilities for Buy & Orders modules
Clean, maintainable, type-safe, and production-ready

Uses centralized client & robust helpers from utils.elasticsearch_client
All functions are safe, logged, and follow DRY + SOLID principles
"""

from __future__ import annotations

import logging
from typing import Any, Dict, Optional
from django.conf import settings

from utils.elasticsearch_utils import (
    create_index_if_not_exists,
    safe_index,
    safe_delete,
    safe_search,
    safe_exists,
)

logger = logging.getLogger(__name__)

# ────────────────────── Index Mappings (Centralized) ──────────────────────
# Move these to apps/buy/elasticsearch/indices.py for even cleaner structure

PRODUCTION_ORDER_MAPPINGS = {
    "properties": {
        "car": {"type": "text", "analyzer": "standard"},
        "driver": {"type": "text", "analyzer": "standard"},
        "agriculture": {"type": "text", "analyzer": "standard"},
        "product": {"type": "text", "analyzer": "standard"},
        "product_owner": {"type": "text", "analyzer": "standard"},
        "created_at": {"type": "date"},
    }
}

BANK_ACCOUNT_MAPPINGS = {
    "properties": {
        "owner_name": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
        "account_number": {"type": "keyword"},
        "bank_name": {"type": "text"},
    }
}

SELLER_MAPPINGS = {
    "properties": {
        "name": {"type": "text", "analyzer": "standard"},
        "national_id": {"type": "keyword"},
        "bank_account": {"type": "keyword"},
    }
}

PRODUCT_INFORMATION_MAPPINGS = {
    "properties": {
        "product_name": {
            "type": "text",
            "analyzer": "persian" if getattr(settings, 'USE_PERSIAN_ANALYZER', False) else "standard"
        },
        "quantity": {"type": "integer"},
        "unit": {"type": "keyword"},
        "category": {"type": "keyword"},
    }
}

PURCHASE_ORDER_MAPPINGS = {
    "properties": {
        "status": {"type": "keyword"},
        "product_name": {"type": "text", "analyzer": "standard"},
        "estimated_price": {"type": "long"},
        "final_price": {"type": "long"},
        "order_date": {"type": "date"},
    }
}

INVOICE_MAPPINGS = {
    "properties": {
        "invoice_number": {"type": "keyword"},
        "title": {"type": "text"},
        "description": {"type": "text"},
        "seller_name": {"type": "text"},
        "amount": {"type": "long"},
        "issue_date": {"type": "date"},
    }
}

PAYMENT_MAPPINGS = {
    "properties": {
        "amount": {"type": "long"},
        "payment_type": {"type": "keyword"},
        "from_account": {"type": "keyword"},
        "to_account": {"type": "keyword"},
        "payment_date": {"type": "date"},
        "status": {"type": "keyword"},
    }
}

# ────────────────────── Production Order ──────────────────────
def create_index_production_order() -> None:
    """Ensure production_order index exists with proper mappings."""
    create_index_if_not_exists("production_order", PRODUCTION_ORDER_MAPPINGS)


def index_production_order(validated_data: Dict[str, Any]) -> None:
    """Index a ProductionOrder instance safely."""
    doc_id = str(validated_data.get("id"))
    if not doc_id or doc_id == "None":
        logger.warning("Attempted to index ProductionOrder without valid ID")
        return

    document = {
        "car": _safe_get_car_plate(validated_data),
        "driver": _safe_get_driver_name(validated_data),
        "agriculture": _safe_get(validated_data, "order_information.agriculture.name", "unknown"),
        "product": _safe_get(validated_data, "order_information.product.name", "unknown"),
        "product_owner": _safe_get(validated_data, "order_information.product_owner.contact.name", "unknown"),
        "created_at": validated_data.get("created_at") or __import__("datetime").datetime.utcnow().isoformat(),
    }

    safe_index(index="production_order", doc_id=doc_id, document=document)
    logger.debug(f"Indexed production_order:{doc_id}")


def delete_production_order(document_id: str) -> None:
    safe_delete("production_order", document_id)


def search_production_order(keyword: str) -> list[dict]:
    query = {
        "multi_match": {
            "query": keyword,
            "fields": ["car^3", "driver^2", "agriculture", "product", "product_owner"],
            "type": "best_fields",
            "fuzziness": "AUTO"
        }
    }
    return safe_search("production_order", query, size=100)


# ────────────────────── Reusable Helpers ──────────────────────
def _safe_get(data: dict, path: str, default: Any = "") -> Any:
    """Safely extract nested value using dot notation."""
    try:
        for key in path.split("."):
            data = data[key]
        return data or default
    except (KeyError, TypeError, AttributeError):
        return default


def _safe_get_car_plate(data: dict) -> str:
    try:
        car = data["car"]["car"]
        return f"{car['prefix_number']}{car['alphabet']}{car['postfix_number']}-{car['city_code']}"
    except Exception:
        return "unknown"


def _safe_get_driver_name(data: dict) -> str:
    try:
        return data["car"]["driver"]["contact"][0]["name"]
    except Exception:
        return "unknown"


# ────────────────────── Generic Indexers (DRY) ──────────────────────
def _generic_create_index(index_name: str, mappings: dict) -> None:
    create_index_if_not_exists(index_name, mappings)


def _generic_index(index_name: str, doc_id: str, fields: Dict[str, Any]) -> None:
    if not doc_id:
        return
    safe_index(index=index_name, doc_id=str(doc_id), document=fields)


def _generic_delete(index_name: str, doc_id: str) -> None:
    safe_delete(index_name, str(doc_id))


# ────────────────────── Bank Account ──────────────────────
create_index_bank_account = lambda: _generic_create_index("bank_account", BANK_ACCOUNT_MAPPINGS)
index_bank_account = lambda data: _generic_index("bank_account", data.get("id"), {
    "owner_name": data.get("owner_name", ""),
    "account_number": data.get("account_number", ""),
    "bank_name": data.get("bank_name", ""),
})
delete_bank_account = lambda doc_id: _generic_delete("bank_account", doc_id)


# ────────────────────── Seller ──────────────────────
create_index_seller = lambda: _generic_create_index("seller", SELLER_MAPPINGS)
index_seller = lambda data: _generic_index("seller", data.get("id"), {
    "name": data.get("name", ""),
    "national_id": data.get("national_id", ""),
    "bank_account": data.get("bank_account", ""),
})
delete_seller = lambda doc_id: _generic_delete("seller", doc_id)


# ────────────────────── Product Information ──────────────────────
create_index_product_information = lambda: _generic_create_index("product_information", PRODUCT_INFORMATION_MAPPINGS)
index_product_information = lambda data: _generic_index("product_information", data.get("id"), {
    "product_name": data.get("product_name", ""),
    "quantity": data.get("quantity", 0),
    "unit": data.get("unit", ""),
    "category": data.get("category", ""),
})
delete_product_information = lambda doc_id: _generic_delete("product_information", doc_id)


# ────────────────────── Purchase Order ──────────────────────
create_index_purchase_order = lambda: _generic_create_index("purchase_order", PURCHASE_ORDER_MAPPINGS)
index_purchase_order = lambda data: _generic_index("purchase_order", data.get("id"), {
    "status": data.get("status", ""),
    "product_name": _safe_get(data, "product.product_name", "unknown"),
    "estimated_price": data.get("estimated_price", 0),
    "final_price": data.get("final_price", 0),
    "order_date": data.get("created_at"),
})
delete_purchase_order = lambda doc_id: _generic_delete("purchase_order", doc_id)


# ────────────────────── Invoice ──────────────────────
create_index_invoice = lambda: _generic_create_index("invoice", INVOICE_MAPPINGS)
index_invoice = lambda data: _generic_index("invoice", data.get("id"), {
    "invoice_number": data.get("invoice_number", ""),
    "title": data.get("title", ""),
    "description": data.get("description", ""),
    "seller_name": _safe_get(data, "seller.name", "unknown"),
    "amount": data.get("amount", 0),
    "issue_date": data.get("issue_date"),
})
delete_invoice = lambda doc_id: _generic_delete("invoice", doc_id)


# ────────────────────── Payment ──────────────────────
create_index_payment = lambda: _generic_create_index("payment", PAYMENT_MAPPINGS)
index_payment = lambda data: _generic_index("payment", data.get("id"), {
    "amount": data.get("amount", 0),
    "payment_type": data.get("payment_type", ""),
    "from_account": _safe_get(data, "from_account.account_number", "unknown"),
    "to_account": _safe_get(data, "to_account.account_number", "unknown"),
    "payment_date": data.get("created_at"),
    "status": data.get("status", "pending"),
})
delete_payment = lambda doc_id: _generic_delete("payment", doc_id)