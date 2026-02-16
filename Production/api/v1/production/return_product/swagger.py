# api/v1/production/return_product/swagger.py
"""
Swagger-specific serializers for documenting return product actions.
"""

from utils.CustomSerializer.custom_serializer import CustomSerializer
from apps.core.documents import CheckStatus
from apps.production.documents import ReturnProduct


class VerifyActionSwagger(CustomSerializer):
    class Meta:
        model = CheckStatus
        fields = ["status", "description"]


class ChangeReturnTypeSwagger(CustomSerializer):
    class Meta:
        model = ReturnProduct
        fields = ["return_type"]


class ChangeReceiverUnitSwagger(CustomSerializer):
    class Meta:
        model = ReturnProduct
        fields = ["receiver_delivery_unit"]


class ChangeUsefulStatusSwagger(CustomSerializer):
    class Meta:
        model = ReturnProduct
        fields = ["is_useful"]


class ChangeRepackStatusSwagger(CustomSerializer):
    class Meta:
        model = ReturnProduct
        fields = ["is_repack"]