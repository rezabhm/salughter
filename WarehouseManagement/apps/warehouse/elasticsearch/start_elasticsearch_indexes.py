# apps/warehouse/elasticsearch/start_elasticsearch_indexes.py
"""
Elasticsearch index initialization for WarehouseManagement module.
Safe, idempotent, production-ready.
"""

from __future__ import annotations

import logging

from django.conf import settings
from utils.elasticsearch import (
    get_elasticsearch_client,
    create_index_if_not_exists,
)

from apps.warehouse.elasticsearch.indices import (
    warehouse_index_mappings,
    inventory_index_mappings,
    transaction_index_mappings,
)

logger = logging.getLogger(__name__)


def _create_warehouse_indexes() -> None:
    es = get_elasticsearch_client()

    create_index_if_not_exists("warehouse", warehouse_index_mappings)
    create_index_if_not_exists("inventory", inventory_index_mappings)
    create_index_if_not_exists("transaction", transaction_index_mappings)

    logger.info("All WarehouseManagement Elasticsearch indexes initialized successfully")


def run_warehouse_index_builder() -> None:
    if not getattr(settings, "ELASTICSEARCH_STATUS", False):
        logger.info("ELASTICSEARCH_STATUS=False — skipping Warehouse index initialization")
        return

    try:
        get_elasticsearch_client()
        logger.info("Elasticsearch is healthy — initializing Warehouse indexes")
        _create_warehouse_indexes()
        logger.info("WarehouseManagement: All Elasticsearch indexes initialized successfully")
    except Exception as exc:
        error_msg = "Failed to initialize WarehouseManagement Elasticsearch indexes"
        logger.critical(error_msg, exc_info=True)
        if not settings.DEBUG:
            raise RuntimeError(error_msg) from exc
        logger.warning("DEBUG mode: Continuing despite Warehouse index failure")