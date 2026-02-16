# apps/orders/signals.py
"""
Signal handlers for Orders module documents.

Ensures Elasticsearch indexes remain in sync with MongoDB changes:
- post_save: serialize and index the document (create or update)
- post_delete: remove document from index

Robust, production-ready implementation with:
- Type hints
- Safe change detection (avoid unnecessary re-indexing)
- Comprehensive error handling (signals must not break core operations)
- Detailed logging placeholders
"""

from __future__ import annotations

import logging
from typing import Type

from mongoengine import signals

from apps.orders.documents import (
    BankAccount,
    Seller,
    ProductInformation,
    PurchaseOrder,
    Invoice,
    Payment,
)
from apps.orders.serializers import (
    BankAccountSerializer,
    PurchaseOrderSerializer,
    InvoiceSerializer,
    PaymentSerializer,
)
from apps.orders.elasticsearch.utils import (
    index_bank_account,
    delete_bank_account,
    index_purchase_order,
    delete_purchase_order,
    index_invoice,
    delete_invoice,
    index_payment,
    delete_payment,
)

logger = logging.getLogger(__name__)


def _generic_index_handler(
    model: Type,
    serializer_class,
    index_function,
):
    """
    Factory function that returns a post_save signal handler for a given model.

    Avoids code duplication across multiple similar models.
    """
    def handler(sender, document, **kwargs):
        if not isinstance(document, model):
            return

        # Optimization: skip re-indexing if no fields changed (only on updates)
        if not kwargs.get("created", False) and not document._get_changed_fields():
            return

        try:
            serialized_data = serializer_class(document).data
            index_function(serialized_data)
            logger.debug(f"Indexed {model.__name__} {document.id} in Elasticsearch")
        except Exception as exc:
            logger.error(
                f"[Orders Signal Error] Failed to index {model.__name__} {getattr(document, 'id', 'unknown')}",
                exc_info=exc,
            )

    return handler


def _generic_delete_handler(
    model: Type,
    delete_function,
):
    """
    Factory function that returns a post_delete signal handler for a given model.
    """
    def handler(sender, document, **kwargs):
        if not isinstance(document, model):
            return

        try:
            delete_function(str(document.id))
            logger.debug(f"Deleted {model.__name__} {document.id} from Elasticsearch index")
        except Exception as exc:
            logger.error(
                f"[Orders Signal Error] Failed to delete {model.__name__} {getattr(document, 'id', 'unknown')} from index",
                exc_info=exc,
            )

    return handler


# ────────────────────── Connect Signals (clean and explicit) ──────────────────────

# BankAccount
signals.post_save.connect(
    _generic_index_handler(BankAccount, BankAccountSerializer, index_bank_account),
    sender=BankAccount,
)
signals.post_delete.connect(
    _generic_delete_handler(BankAccount, delete_bank_account),
    sender=BankAccount,
)

# PurchaseOrder
signals.post_save.connect(
    _generic_index_handler(PurchaseOrder, PurchaseOrderSerializer, index_purchase_order),
    sender=PurchaseOrder,
)
signals.post_delete.connect(
    _generic_delete_handler(PurchaseOrder, delete_purchase_order),
    sender=PurchaseOrder,
)

# Invoice
signals.post_save.connect(
    _generic_index_handler(Invoice, InvoiceSerializer, index_invoice),
    sender=Invoice,
)
signals.post_delete.connect(
    _generic_delete_handler(Invoice, delete_invoice),
    sender=Invoice,
)

# Payment
signals.post_save.connect(
    _generic_index_handler(Payment, PaymentSerializer, index_payment),
    sender=Payment,
)
signals.post_delete.connect(
    _generic_delete_handler(Payment, delete_payment),
    sender=Payment,
)