# api/v1/orders/order_item/swagger.py
"""
Swagger-specific serializers for documenting custom OrderItem modification actions.

Keeps documentation clean and consistent with other modules.
"""

from utils.CustomSerializer.custom_serializer import CustomSerializer
from apps.order.documents import OrderItem


class ChangeProductSwagger(CustomSerializer):
    class Meta:
        model = OrderItem
        fields = ["product"]


class ChangeQuantitySwagger(CustomSerializer):
    class Meta:
        model = OrderItem
        fields = ["number"]


class ChangeWeightSwagger(CustomSerializer):
    class Meta:
        model = OrderItem
        fields = ["weight"]