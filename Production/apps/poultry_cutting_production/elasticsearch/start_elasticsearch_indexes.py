# apps/poultry_cutting_production/elasticsearch/start_elasticsearch_indexes.py
"""
Elasticsearch index initialization for Poultry Cutting Production module.
Safe, idempotent, production-ready.
"""

from __future__ import annotations

import logging

from django.conf import settings
from utils.elasticsearch import (
    get_elasticsearch_client,
    create_index_if_not_exists,
)

from apps.poultry_cutting_production.elasticsearch.indices import (
    poultry_cutting_production_series_mappings,
    poultry_cutting_import_product_mappings,
    poultry_cutting_export_product_mappings,
    poultry_cutting_return_product_mappings,
)

logger = logging.getLogger(__name__)


def _create_poultry_cutting_indexes() -> None:
    es = get_elasticsearch_client()

    create_index_if_not_exists("poultry_cutting_production_series", poultry_cutting_production_series_mappings)
    create_index_if_not_exists("poultry_cutting_import_product", poultry_cutting_import_product_mappings)
    create_index_if_not_exists("poultry_cutting_export_product", poultry_cutting_export_product_mappings)
    create_index_if_not_exists("poultry_cutting_return_product", poultry_cutting_return_product_mappings)

    logger.info("All Poultry Cutting Production Elasticsearch indexes initialized successfully")


def run_poultry_cutting_index_builder() -> None:
    if not getattr(settings, "ELASTICSEARCH_STATUS", False):
        logger.info("ELASTICSEARCH_STATUS=False — skipping Poultry Cutting Production index initialization")
        return

    try:
        get_elasticsearch_client()
        logger.info("Elasticsearch is healthy — initializing Poultry Cutting Production indexes")
        _create_poultry_cutting_indexes()
        logger.info("Poultry Cutting Production: All Elasticsearch indexes initialized successfully")
    except Exception as exc:
        error_msg = "Failed to initialize Poultry Cutting Production Elasticsearch indexes"
        logger.critical(error_msg, exc_info=True)
        if not settings.DEBUG:
            raise RuntimeError(error_msg) from exc
        logger.warning("DEBUG mode: Continuing despite index failure")