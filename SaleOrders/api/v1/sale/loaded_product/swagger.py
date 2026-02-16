# api/v1/sale/loaded_product/swagger.py
"""
Swagger-specific serializers for documenting custom LoadedProduct actions.
"""

from utils.CustomSerializer.custom_serializer import CustomSerializer
from apps.sale.documents import LoadedProduct


class ChangeProductSwagger(CustomSerializer):
    class Meta:
        model = LoadedProduct
        fields = ["product"]


class ChangePriceSwagger(CustomSerializer):
    class Meta:
        model = LoadedProduct
        fields = ["price"]


class ChangePricingBasisSwagger(CustomSerializer):
    class Meta:
        model = LoadedProduct
        fields = ["is_weight_base"]


class ChangeCarSwagger(CustomSerializer):
    class Meta:
        model = LoadedProduct
        fields = ["car"]