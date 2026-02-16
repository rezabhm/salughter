# apps/orders/elasticsearch/start_elasticsearch_indexes.py
"""
Elasticsearch index initialization for Orders module.
Professional, safe, extensible, and production-ready.
"""

from __future__ import annotations

import logging

from django.conf import settings
from utils.elasticsearch_utils import (
    get_elasticsearch_client,
    create_index_if_not_exists,
)

# Import index mappings (centralized location recommended)
from apps.orders.elasticsearch.indices import (
    bank_account_index_mappings,
    seller_index_mappings,
    product_information_index_mappings,
    purchase_order_index_mappings,
    invoice_index_mappings,
    payment_index_mappings,
)

logger = logging.getLogger(__name__)


# Mapping between index name and its mappings
_ORDER_INDEXES = {
    "bank_account": bank_account_index_mappings,
    "seller": seller_index_mappings,
    "product_information": product_information_index_mappings,
    "purchase_order": purchase_order_index_mappings,
    "invoice": invoice_index_mappings,
    "payment": payment_index_mappings,
}


def _create_orders_indexes() -> None:
    """
    Ensure all required Elasticsearch indexes for Orders module exist.
    Fully idempotent — safe to run on every application startup.
    """
    created_count = 0
    for index_name, mappings in _ORDER_INDEXES.items():

        try:
            create_index_if_not_exists(
                index_name=index_name,
                mappings=mappings,
            )
            logger.info(f"Index '{index_name}' is ready (created or already exists)")
            created_count += 1
        except Exception as exc:
            logger.error(f"Failed to initialize index '{index_name}': {exc}", exc_info=True)
            raise

    logger.info(f"All Orders module indexes initialized successfully ({created_count}/{len(_ORDER_INDEXES)})")


def run_orders_index_builder() -> None:
    """
    Public entry point — called from entrypoint.sh or management command.
    Respects ELASTICSEARCH_STATUS and fails gracefully in DEBUG mode.
    """
    if not getattr(settings, "ELASTICSEARCH_STATUS", False):
        logger.info("ELASTICSEARCH_STATUS=False — skipping Orders index initialization")
        return

    try:
        # get_elasticsearch_client() already waits for healthy cluster
        get_elasticsearch_client()
        logger.info("Elasticsearch is healthy — initializing Orders module indexes")

        _create_orders_indexes()
        logger.info("Orders module: All Elasticsearch indexes initialized successfully")

    except Exception as exc:
        error_msg = "Critical failure during Orders Elasticsearch index initialization"
        logger.critical(error_msg, exc_info=True)

        if settings.DEBUG:
            logger.warning("DEBUG mode: Continuing despite Orders index failure")
        else:
            raise RuntimeError(error_msg) from exc