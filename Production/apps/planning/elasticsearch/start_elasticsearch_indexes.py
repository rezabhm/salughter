# apps/planning/elasticsearch/start_elasticsearch_indexes.py
"""
Elasticsearch index initialization for Planning module.
Safe, idempotent, production-ready.
"""

from __future__ import annotations

import logging

from django.conf import settings
from utils.elasticsearch import (
    get_elasticsearch_client,
    create_index_if_not_exists,
)

from apps.planning.elasticsearch.indices import (
    planning_series_index_mappings,
    planning_series_cell_index_mappings,
)

logger = logging.getLogger(__name__)


def _create_planning_indexes() -> None:
    es = get_elasticsearch_client()

    create_index_if_not_exists("planning_series", planning_series_index_mappings)
    create_index_if_not_exists("planning_series_cell", planning_series_cell_index_mappings)

    logger.info("All Planning module Elasticsearch indexes initialized successfully")


def run_planning_index_builder() -> None:
    if not getattr(settings, "ELASTICSEARCH_STATUS", False):
        logger.info("ELASTICSEARCH_STATUS=False — skipping Planning index initialization")
        return

    try:
        get_elasticsearch_client()
        logger.info("Elasticsearch is healthy — initializing Planning indexes")
        _create_planning_indexes()
        logger.info("Planning module: All Elasticsearch indexes initialized successfully")
    except Exception as exc:
        error_msg = "Failed to initialize Planning Elasticsearch indexes"
        logger.critical(error_msg, exc_info=True)
        if not settings.DEBUG:
            raise RuntimeError(error_msg) from exc
        logger.warning("DEBUG mode: Continuing despite Planning index failure")