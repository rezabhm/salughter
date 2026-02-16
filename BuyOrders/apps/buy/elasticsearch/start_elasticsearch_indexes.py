# apps/buy/elasticsearch/start_elasticsearch_indexes.py
"""
Elasticsearch index initialization for BuyOrders module.
Safe, idempotent, production-ready index creation.
"""

from __future__ import annotations

import logging
from typing import Callable

from django.conf import settings
from utils.elasticsearch_utils import (
    get_elasticsearch_client,
    create_index_if_not_exists,
)

# Import index definitions
from apps.buy.elasticsearch.indices import (
    production_order_index_mappings,
)

logger = logging.getLogger(__name__)


def _create_buy_indexes() -> None:
    """
    Create all Elasticsearch indexes required by the BuyOrders service.
    Idempotent — safe to run on every startup.
    """
    es = get_elasticsearch_client()

    # Production Order Index
    create_index_if_not_exists(
        index_name="production_order",
        mappings=production_order_index_mappings,
    )
    logger.info("Index 'production_order' ensured (created or already exists)")


def run_buy_index_builder() -> None:
    """
    Entry point for management command or startup script.
    Respects ELASTICSEARCH_STATUS and gracefully handles unavailable ES.
    """
    if not getattr(settings, "ELASTICSEARCH_STATUS", False):
        logger.info("ELASTICSEARCH_STATUS=False — skipping BuyOrders index initialization")
        return

    try:
        # Use the robust client that already waits for healthy cluster
        get_elasticsearch_client()
        logger.info("Elasticsearch is available and healthy — initializing BuyOrders indexes")

        _create_buy_indexes()
        logger.info("All BuyOrders Elasticsearch indexes initialized successfully")

    except Exception as exc:
        error_msg = f"Failed to initialize BuyOrders Elasticsearch indexes: {exc}"
        logger.error(error_msg, exc_info=True)

        if not settings.DEBUG:
            # In production: fail fast if ES indexes are critical
            raise RuntimeError(error_msg) from exc
        else:
            logger.warning("DEBUG mode: Continuing despite Elasticsearch index failure")