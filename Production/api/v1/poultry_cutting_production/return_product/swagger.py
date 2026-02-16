# api/v1/poultry_cutting_production/return_product/swagger.py
"""
Swagger-specific serializers for documenting return product actions.
"""

from utils.CustomSerializer.custom_serializer import CustomSerializer
from apps.core.documents import CheckStatus
from apps.poultry_cutting_production.documents import PoultryCuttingReturnProduct


class VerifyActionSwagger(CustomSerializer):
    """
    Payload for verify/unverify actions.
    Includes optional quality flags.
    """
    class Meta:
        model = CheckStatus
        fields = ["status", "description"]


class ChangeReturnTypeSwagger(CustomSerializer):
    class Meta:
        model = PoultryCuttingReturnProduct
        fields = ["return_type"]


class ChangeUsefulStatusSwagger(CustomSerializer):
    class Meta:
        model = PoultryCuttingReturnProduct
        fields = ["is_useful"]


class ChangeRepackStatusSwagger(CustomSerializer):
    class Meta:
        model = PoultryCuttingReturnProduct
        fields = ["is_repack"]


class ChangeReceiverUnitSwagger(CustomSerializer):
    class Meta:
        model = PoultryCuttingReturnProduct
        fields = ["receiver_delivery_unit"]