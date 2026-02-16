# apps/production/elasticsearch/start_elasticsearch_indexes.py
"""
Elasticsearch index initialization for the Production module.
Safe, idempotent, production-ready.
"""

from __future__ import annotations

import logging

from django.conf import settings
from utils.elasticsearch import (
    get_elasticsearch_client,
    create_index_if_not_exists,
)

from apps.production.elasticsearch.indices import (
    production_series_mappings,
    import_product_mappings,
    import_product_from_warehouse_mappings,
    export_product_mappings,
    return_product_mappings,

)

logger = logging.getLogger(__name__)


def _create_production_indexes() -> None:

    es = get_elasticsearch_client()

    create_index_if_not_exists("production_series", production_series_mappings)
    create_index_if_not_exists("import_product", import_product_mappings)
    create_index_if_not_exists("import_product_from_warehouse", import_product_from_warehouse_mappings)
    create_index_if_not_exists("export_product", export_product_mappings)
    create_index_if_not_exists("return_product", return_product_mappings)

    logger.info("All Production module Elasticsearch indexes initialized successfully")


def run_production_index_builder() -> None:
    """
    """
    if not getattr(settings, "ELASTICSEARCH_STATUS", False):
        logger.info("ELASTICSEARCH_STATUS=False — skipping Production index initialization")
        return

    try:
        get_elasticsearch_client()
        logger.info("Elasticsearch is healthy — initializing Production & Planning indexes")
        _create_production_indexes()
        logger.info("Production module: All Elasticsearch indexes (including planning) initialized successfully")
    except Exception as exc:
        error_msg = "Failed to initialize Production Elasticsearch indexes"
        logger.critical(error_msg, exc_info=True)
        if not settings.DEBUG:
            raise RuntimeError(error_msg) from exc
        logger.warning("DEBUG mode: Continuing despite Production index failure")