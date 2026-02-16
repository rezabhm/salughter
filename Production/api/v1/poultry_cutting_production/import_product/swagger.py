# api/v1/poultry_cutting_production/import_product/swagger.py
"""
Swagger-specific serializers for documenting import product workflow actions.
"""

from utils.CustomSerializer.custom_serializer import CustomSerializer
from apps.core.documents import CheckStatus


class WorkflowActionSwagger(CustomSerializer):
    """
    Payload for verify/cancel actions.
    Allows setting status (True/False) and optional description.
    """
    class Meta:
        model = CheckStatus
        fields = ["status", "description"]