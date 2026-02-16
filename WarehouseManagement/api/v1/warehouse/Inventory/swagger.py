# api/v1/warehouse/inventory/swagger.py
"""
Swagger-specific serializers for documenting inventory actions.
"""

from utils.CustomSerializer.custom_serializer import CustomSerializer
from apps.warehouse.documents import Inventory, Quantity


class AdjustQuantitySwagger(CustomSerializer):
    """
    Payload for stock adjustment actions.
    """
    class Meta:
        model = Quantity
        fields = ["weight", "number"]


class TransferStockSwagger(CustomSerializer):
    class Meta:
        model = Inventory
        fields = ["warehouse"]


class ExpireStockSwagger(CustomSerializer):
    class Meta:
        model = Inventory
        fields = []


class RepackStockSwagger(CustomSerializer):
    class Meta:
        model = Inventory
        fields = []