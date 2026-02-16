# api/v1/production/production_series/swagger.py
"""
Swagger-specific serializers for documenting production series actions.
"""

from utils.CustomSerializer.custom_serializer import CustomSerializer
from apps.core.documents import DateUser
from apps.production.documents import ProductionSeries


class WorkflowActionSwagger(CustomSerializer):
    """
    Empty payload for start/finish/restart actions.
    """
    class Meta:
        model = DateUser
        fields = []


class ChangeProductOwnerSwagger(CustomSerializer):
    class Meta:
        model = ProductionSeries
        fields = ["product_owner"]