# apps/buy/signals.py
"""
Signal handlers for ProductionOrder document.

These signals ensure that Elasticsearch index is kept in sync with MongoDB changes:
- On save (create or update): index the document
- On delete: remove from index

Uses serializer for consistent data structure and safe field exposure.
"""

from mongoengine import signals

from apps.buy.documents import ProductionOrder
from apps.buy.elasticsearch.utils import index_product_order, delete_product_order
from apps.buy.serializer import ProductionOrderSerializer


@signals.post_save.connect
def index_production_order_on_save(sender, document: ProductionOrder, **kwargs):
    """
    Signal handler for post_save on ProductionOrder.

    Serializes the document and indexes it in Elasticsearch.
    Handles both creation and updates safely.
    """
    if not isinstance(document, ProductionOrder):
        return

    # Avoid re-indexing if it's a raw save without changes (optional optimization)
    if kwargs.get("created") is False and not document._get_changed_fields():
        return

    try:
        serialized_data = ProductionOrderSerializer(document).data
        index_product_order(serialized_data)
    except Exception as e:
        # In production, replace with proper logging (e.g., logger.exception)
        # Never let signal fail silently in dev, but don't crash the save
        print(f"[ProductionOrder Signal Error] Failed to index document {document.id}: {e}")


@signals.post_delete.connect
def delete_production_order_on_delete(sender, document: ProductionOrder, **kwargs):
    """
    Signal handler for post_delete on ProductionOrder.

    Removes the document from Elasticsearch index using its ID.
    """
    if not isinstance(document, ProductionOrder):
        return

    try:
        delete_product_order(str(document.id))
    except Exception as e:
        print(f"[ProductionOrder Signal Error] Failed to delete from index {document.id}: {e}")
