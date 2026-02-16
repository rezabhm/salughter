# api/v1/planning/planning_series/swagger.py
"""
Swagger-specific serializers for documenting PlanningSeries actions.
"""

from utils.CustomSerializer.custom_serializer import CustomSerializer
from apps.planning.documents import PlanningSeries


class FinishedActionSwagger(CustomSerializer):
    """
    Empty payload for finishing a series (no input required).
    """
    class Meta:
        model = PlanningSeries
        fields = []