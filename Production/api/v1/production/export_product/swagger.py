# api/v1/production/export_product/swagger.py
"""
Swagger-specific serializers for documenting export product actions.
"""

from utils.CustomSerializer.custom_serializer import CustomSerializer
from apps.core.documents import CheckStatus
from apps.production.documents import ExportProduct, ProductInformation


class VerifyActionSwagger(CustomSerializer):
    """
    Payload for verify/unverify actions.
    """
    class Meta:
        model = CheckStatus
        fields = ["status", "description"]


class ChangeReceiverUnitSwagger(CustomSerializer):
    class Meta:
        model = ExportProduct
        fields = ["receiver_delivery_unit"]


class ChangeProductSwagger(CustomSerializer):
    class Meta:
        model = ExportProduct
        fields = ["product"]


class ChangeProductInformationSwagger(CustomSerializer):
    class Meta:
        model = ProductInformation
        fields = ["weight", "number"]