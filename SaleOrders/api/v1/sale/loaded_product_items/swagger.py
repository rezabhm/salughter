# api/v1/sale/loaded_product_item/swagger.py
"""
Swagger-specific serializers for documenting custom LoadedProductItem actions.
"""

from utils.CustomSerializer.custom_serializer import CustomSerializer
from apps.sale.documents import LoadedProductItem


class ChangeWeightSwagger(CustomSerializer):
    class Meta:
        model = LoadedProductItem
        fields = ["weight"]


class ChangeQuantitySwagger(CustomSerializer):
    class Meta:
        model = LoadedProductItem
        fields = ["number"]