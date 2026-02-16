# apps/sale/elasticsearch/start_elasticsearch_indexes.py
"""
Elasticsearch index initialization for Sale (Truck Loading) module.
Safe, idempotent, production-ready.
"""

from __future__ import annotations

import logging

from django.conf import settings
from utils.elasticsearch import (
    get_elasticsearch_client,
    create_index_if_not_exists,
)

from apps.sale.elasticsearch.indices import (
    truck_loading_index_mappings,
    loaded_product_index_mappings,
    loaded_product_item_index_mappings,
)

logger = logging.getLogger(__name__)


def _create_sale_indexes() -> None:
    es = get_elasticsearch_client()

    create_index_if_not_exists("truck_loading", truck_loading_index_mappings)
    create_index_if_not_exists("loaded_product", loaded_product_index_mappings)
    create_index_if_not_exists("loaded_product_item", loaded_product_item_index_mappings)

    logger.info("All Sale module Elasticsearch indexes initialized successfully")


def run_sale_index_builder() -> None:
    if not getattr(settings, "ELASTICSEARCH_STATUS", False):
        logger.info("ELASTICSEARCH_STATUS=False — skipping Sale index initialization")
        return

    try:
        get_elasticsearch_client()
        logger.info("Elasticsearch is healthy — initializing Sale indexes")
        _create_sale_indexes()
        logger.info("Sale module: All Elasticsearch indexes initialized successfully")
    except Exception as exc:
        error_msg = "Failed to initialize Sale Elasticsearch indexes"
        logger.critical(error_msg, exc_info=True)
        if not settings.DEBUG:
            raise RuntimeError(error_msg) from exc
        logger.warning("DEBUG mode: Continuing despite Sale index failure")