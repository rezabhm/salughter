# api/v1/warehouse/transaction/swagger.py
"""
Swagger-specific serializers for documenting transaction actions.
"""

from utils.CustomSerializer.custom_serializer import CustomSerializer
from apps.core.documents import CheckStatus
from apps.warehouse.documents import Transaction, Quantity


class VerifyActionSwagger(CustomSerializer):
    """
    Payload for verify/unverify actions.
    """
    class Meta:
        model = CheckStatus
        fields = ["status", "description"]


class ChangeQuantitySwagger(CustomSerializer):
    class Meta:
        model = Quantity
        fields = ["weight", "number"]


class ChangeStorageLocationSwagger(CustomSerializer):
    class Meta:
        model = Transaction
        fields = ["storage_location"]


class AddDescriptionSwagger(CustomSerializer):
    class Meta:
        model = Transaction
        fields = ["description"]