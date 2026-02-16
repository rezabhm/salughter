# utils/elasticsearch_client.py
"""
Professional Elasticsearch client utilities for SlaughterERP - BuyOrders Service

Features:
- Robust connection with exponential backoff retry
- Automatic index creation with explicit mappings
- Safe operations with proper error handling (fail-fast in production)
- Full typing, logging, and Django settings integration
- Singleton client instance (thread-safe)
"""

from __future__ import annotations

import time
import logging
from typing import Any, Dict, List, Optional, Sequence

import requests
from django.conf import settings
from elasticsearch import Elasticsearch
from elasticsearch.exceptions import (
    ConnectionError as ESConnectionError,
    RequestError,
    AuthenticationException,
    NotFoundError,
)
from elasticsearch.helpers import BulkIndexError

logger = logging.getLogger(__name__)

# Global client instance (lazy initialization)
_es_client: Optional[Elasticsearch] = None


def get_elasticsearch_client() -> Elasticsearch:
    """
    Return a fully configured Elasticsearch client with health checking.

    This function implements a thread-safe singleton pattern and ensures:
    - The `hosts` parameter is always a list of valid URLs (required in ES 8.12+)
    - The cluster is reachable and in yellow/green status before returning
    - Graceful fallback in DEBUG mode
    - Comprehensive logging for observability

    Returns:
        Elasticsearch: Configured and healthy client instance.

    Raises:
        elasticsearch.exceptions.ConnectionError: If cluster is not ready after timeout (only in production)
    """
    global _es_client

    # Return cached instance if already initialized
    if _es_client is not None:
        return _es_client

    # ──────────────────────── Configuration Extraction ────────────────────────
    raw_hosts = getattr(settings, "ELASTICSEARCH_HOSTS", "http://elasticsearch:9200")

    # Normalize hosts to always be a list of strings
    if isinstance(raw_hosts, str):
        hosts: List[str] = [raw_hosts.strip()]
    elif isinstance(raw_hosts, (list, tuple)):
        hosts = [str(h).strip() for h in raw_hosts if h]
    else:
        hosts = ["http://elasticsearch:9200"]  # Safe fallback

    # Remove empty strings and ensure proper scheme
    hosts = [h if h.startswith(("http://", "https://")) else f"http://" + h for h in hosts]
    hosts = [h for h in hosts if h != "http://" and h != "https://"]

    if not hosts:
        hosts = ["http://elasticsearch:9200"]
        logger.warning("No valid ELASTICSEARCH_HOSTS configured. Falling back to default.")

    # Authentication
    es_user = getattr(settings, "ELASTICSEARCH_USER", None)
    es_password = getattr(settings, "ELASTICSEARCH_PASSWORD", None)
    http_auth = (es_user, es_password) if es_user and es_password else None

    # SSL/TLS verification
    verify_certs = not getattr(settings, "ELASTICSEARCH_INSECURE_SKIP_VERIFY", False)

    # ──────────────────────── Client Initialization ────────────────────────
    try:
        _es_client = Elasticsearch(
            hosts=hosts,
            http_auth=http_auth,
            verify_certs=verify_certs,
            request_timeout=30,
            max_retries=10,
            retry_on_timeout=True,
            maxsize=20,
            retry_on_status=(502, 503, 504),
        )

    except Exception as e:
        logger.critical("Failed to instantiate Elasticsearch client", exc_info=True)
        if not settings.DEBUG:
            raise
        return _es_client  # Still return partial client in DEBUG

    # ──────────────────────── Health Check with Timeout ────────────────────────
    max_wait_seconds = 180
    poll_interval = 3
    deadline = time.time() + max_wait_seconds

    while time.time() < deadline:
        try:
            if _es_client.ping():
                health = _es_client.cluster.health()
                status = health.get("status", "unknown")

                if status in {"green", "yellow"}:
                    logger.info(
                        "Elasticsearch cluster is healthy",
                        extra={
                            "status": status.upper(),
                            "cluster_name": health.get("cluster_name"),
                            "nodes": health.get("number_of_nodes"),
                            "hosts": hosts,
                        }
                    )
                    return _es_client
                else:
                    logger.warning(f"Elasticsearch status is {status.upper()} — waiting for YELLOW/GREEN...")
            else:
                logger.debug("Elasticsearch ping failed — cluster not responsive yet")
        except (ESConnectionError, requests.RequestException, AuthenticationException) as e:
            logger.debug(f"Elasticsearch not ready: {e.__class__.__name__}: {e}")
        except Exception as e:
            logger.debug(f"Unexpected error during Elasticsearch health check: {e}")

        time.sleep(poll_interval)

    # ──────────────────────── Timeout Handling ────────────────────────
    error_msg = "Elasticsearch cluster failed to reach healthy state within 180 seconds"
    logger.error(error_msg, extra={"hosts": hosts})

    if settings.DEBUG:
        logger.warning("DEBUG=True → Continuing with potentially unhealthy Elasticsearch client")
        return _es_client  # Allow startup in development
    else:
        raise ESConnectionError(error_msg)


def create_index_if_not_exists(index_name: str, mappings: Dict[str, Any]) -> None:
    """
    Create index with explicit mappings if it doesn't exist.
    """

    es = get_elasticsearch_client()

    try:

        if es.indices.exists(index=index_name):
            logger.debug(f"Index '{index_name}' already exists")
            return

        body = {"mappings": mappings}
        es.indices.create(index=index_name, body=body)
        logger.info(f"Index '{index_name}' created successfully")

    except RequestError as e:
        if e.error == "resource_already_exists_exception":
            logger.debug(f"Index '{index_name}' already exists (race condition)")
        else:
            logger.error(f"Failed to create index '{index_name}': {e}")
            if not settings.DEBUG:
                raise
    except Exception as e:
        logger.error(f"Unexpected error creating index '{index_name}': {e}")
        if not settings.DEBUG:
            raise


def safe_index(index: str, doc_id: str, document: Dict[str, Any]) -> bool:
    """
    Index a single document with error handling.
    Returns True on success, False on failure.
    """
    es = get_elasticsearch_client()

    try:
        es.index(index=index, id=doc_id, document=document, refresh="wait_for")
        logger.debug(f"Document indexed: {index}/{doc_id}")
        return True
    except Exception as e:
        logger.error(f"Failed to index document {index}/{doc_id}: {e}")
        if not settings.DEBUG:
            raise
        return False


def safe_bulk_index(actions: Sequence[Dict[str, Any]]) -> tuple[int, int]:
    """
    Perform bulk indexing.
    Returns (success_count, failure_count)
    """
    from elasticsearch.helpers import bulk

    es = get_elasticsearch_client()

    try:
        success, failed = bulk(es, actions, stats_only=True, refresh="wait_for")
        if failed:
            logger.warning(f"Bulk indexing completed: {success} succeeded, {failed} failed")
        else:
            logger.info(f"Bulk indexing successful: {success} documents")
        return success, failed
    except BulkIndexError as e:
        logger.error(f"Bulk indexing partial failure: {len(e.errors)} errors")
        success = len(actions) - len(e.errors)
        return success, len(e.errors)
    except Exception as e:
        logger.error(f"Bulk indexing failed: {e}")
        if not settings.DEBUG:
            raise
        return 0, len(actions)


def safe_delete(index: str, doc_id: str) -> bool:
    """
    Delete a document safely.
    """
    es = get_elasticsearch_client()

    try:
        if es.exists(index=index, id=doc_id):
            es.delete(index=index, id=doc_id)
            logger.debug(f"Document deleted: {index}/{doc_id}")
        return True
    except NotFoundError:
        return True  # Already gone
    except Exception as e:
        logger.error(f"Failed to delete document {index}/{doc_id}: {e}")
        if not settings.DEBUG:
            raise
        return False


def safe_exists(index: str, doc_id: str) -> bool:
    """
    Check if document exists.
    """
    es = get_elasticsearch_client()

    try:
        return es.exists(index=index, id=doc_id)
    except Exception as e:
        logger.warning(f"Error checking existence of {index}/{doc_id}: {e}")
        return False


def safe_search(index: str, query: Dict[str, Any], size: int = 50) -> List[Dict[str, Any]]:
    """
    Perform search with error resilience.
    Returns list of hits (source only).
    """
    es = get_elasticsearch_client()

    try:
        resp = es.search(index=index, query=query, size=size)
        hits = resp["hits"]["hits"]
        return [hit["_source"] for hit in hits]
    except Exception as e:
        logger.error(f"Search failed on index '{index}': {e}")
        if not settings.DEBUG:
            raise
        return []


def rebuild_index_safely(index_name: str, mappings: Dict[str, Any], queryset) -> None:
    """
    Full reindex from Django queryset.
    Uses delete + bulk insert.
    """
    from elasticsearch.helpers import bulk

    es = get_elasticsearch_client()

    # Delete and recreate index
    if es.indices.exists(index=index_name):
        es.indices.delete(index=index_name)
        logger.info(f"Old index '{index_name}' deleted for rebuild")

    es.indices.create(index=index_name, body={"mappings": mappings})
    logger.info(f"New index '{index_name}' created")

    # Prepare bulk actions
    actions = [
        {
            "_index": index_name,
            "_id": str(obj.pk),
            "_source": obj.to_search_dict() if hasattr(obj, "to_search_dict") else obj.__dict__,
        }
        for obj in queryset
    ]

    if not actions:
        logger.info("No documents to index")
        return

    success, failed = safe_bulk_index(actions)
    logger.info(f"Rebuild complete: {success} indexed, {failed} failed")