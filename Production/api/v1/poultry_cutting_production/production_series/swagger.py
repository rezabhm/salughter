# api/v1/poultry_cutting_production/production_series/swagger.py
"""
Swagger-specific serializers for documenting production series actions.
"""

from utils.CustomSerializer.custom_serializer import CustomSerializer
from apps.core.documents import DateUser
from apps.poultry_cutting_production.documents import PoultryCuttingProductionSeries


class StartFinishActionSwagger(CustomSerializer):
    """
    Empty payload for start/finish/restart actions (no input required).
    """
    class Meta:
        model = DateUser
        fields = []  # Timestamp automatically set


class ChangeProductOwnerSwagger(CustomSerializer):
    class Meta:
        model = PoultryCuttingProductionSeries
        fields = ["product_owner"]