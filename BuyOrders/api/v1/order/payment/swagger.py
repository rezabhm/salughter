# api/v1/orders/payment/swagger.py

"""
Swagger serializer classes for Payment custom actions.

Provides request body schemas specifically for OpenAPI documentation
of workflow and integration actions.
"""
from apps.orders.documents import Payment
from utils.CustomSerializer.custom_serializer import CustomSerializer


class AttachInvoiceSwagger(CustomSerializer):
    """Request schema for linking a payment to an existing invoice."""

    class Meta:
        model = Payment
        fields = ['invoice']


class EmptyActionSwagger(CustomSerializer):
    """Empty schema for actions that require no request body."""
    class Meta:
        model = Payment
        fields = []
