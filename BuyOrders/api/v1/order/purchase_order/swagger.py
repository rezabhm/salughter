# api/v1/orders/purchase_order/swagger.py

"""
Swagger serializer classes for PurchaseOrder custom workflow actions.

Defines request body schemas for accurate OpenAPI documentation
of each step in the multi-stage approval and execution process.
All serializers follow the established project pattern:
  - Actions that only update a CheckStatus field → use CheckStatus model
  - Actions that update additional fields on PurchaseOrder → use PurchaseOrder model
"""

from apps.core.documents import CheckStatus
from apps.orders.documents import PurchaseOrder
from utils.CustomSerializer.custom_serializer import CustomSerializer


class ApprovedByFinanceSwagger(CustomSerializer):
    """Schema for finance department approval/rejection."""
    class Meta:
        model = CheckStatus
        fields = ['status', 'description']


class ApprovedByPurchaserSwagger(CustomSerializer):
    """Schema for purchaser approval including planning fields."""
    class Meta:
        model = PurchaseOrder
        fields = ['approved_by_purchaser', 'estimated_price', 'planned_purchase_date']


class PurchasedSwagger(CustomSerializer):
    """Schema for marking purchase execution with final price."""
    class Meta:
        model = PurchaseOrder
        fields = ['purchased', 'final_price']


class ReceivedSwagger(CustomSerializer):
    """Schema for marking goods receipt and factor status."""
    class Meta:
        model = PurchaseOrder
        fields = ['received', 'have_factor']


class DoneSwagger(CustomSerializer):
    """Schema for final completion of the purchase order."""
    class Meta:
        model = CheckStatus
        fields = ['status', 'description']


class CancelledSwagger(CustomSerializer):
    """Schema for purchase order cancellation."""
    class Meta:
        model = CheckStatus
        fields = ['description']  # status is implicitly True for cancellation