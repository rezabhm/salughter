# api/v1/orders/invoice/swagger.py

"""
Swagger serializer classes for Invoice custom actions.

Defines request schemas specifically for OpenAPI documentation
of workflow-related endpoints.
"""

from apps.orders.documents import Invoice
from utils.CustomSerializer.custom_serializer import CustomSerializer


class AddPurchaseOrdersSwagger(CustomSerializer):
    """Request schema for adding multiple PurchaseOrders to an invoice."""
    class Meta:
        model = Invoice
        fields = ["product_list"]


class MarkPaymentStatusSwagger(CustomSerializer):
    """Empty schema for payment status toggle actions (no body required)."""
    class Meta:
        model = Invoice
        fields = []


class CancelInvoiceSwagger(CustomSerializer):
    """Empty schema for invoice cancellation (no body required)."""
    class Meta:
        model = Invoice
        fields = []