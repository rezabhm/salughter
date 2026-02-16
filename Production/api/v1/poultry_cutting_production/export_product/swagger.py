# api/v1/poultry_cutting_production/export_product/swagger.py
"""
Swagger-specific serializers for documenting export product actions.
"""

from utils.CustomSerializer.custom_serializer import CustomSerializer
from apps.core.documents import CheckStatus


class VerifyActionSwagger(CustomSerializer):
    """
    Payload for verifying (or unverifying) an export product.
    """
    class Meta:
        model = CheckStatus
        fields = ["status", "description"]  # status: True/False, optional description