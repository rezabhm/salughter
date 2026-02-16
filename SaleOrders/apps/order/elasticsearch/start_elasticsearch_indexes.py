# apps/order/elasticsearch/start_elasticsearch_indexes.py
"""
Elasticsearch index initialization for Order module.
Safe, idempotent, production-ready.
"""

from __future__ import annotations

import logging

from django.conf import settings
from utils.elasticsearch import (
    get_elasticsearch_client,
    create_index_if_not_exists,
)

from apps.order.elasticsearch.indices import (
    order_index_mappings,
    order_item_index_mappings,
)

logger = logging.getLogger(__name__)


def _create_order_indexes() -> None:
    es = get_elasticsearch_client()

    create_index_if_not_exists("order", order_index_mappings)
    create_index_if_not_exists("order_item", order_item_index_mappings)

    logger.info("All Order module Elasticsearch indexes initialized successfully")


def run_order_index_builder() -> None:
    if not getattr(settings, "ELASTICSEARCH_STATUS", False):
        logger.info("ELASTICSEARCH_STATUS=False — skipping Order index initialization")
        return

    try:
        get_elasticsearch_client()
        logger.info("Elasticsearch is healthy — initializing Order indexes")
        _create_order_indexes()
        logger.info("Order module: All Elasticsearch indexes initialized successfully")
    except Exception as exc:
        error_msg = "Failed to initialize Order Elasticsearch indexes"
        logger.critical(error_msg, exc_info=True)
        if not settings.DEBUG:
            raise RuntimeError(error_msg) from exc
        logger.warning("DEBUG mode: Continuing despite Order index failure")