# api/v1/warehouse/warehouse/swagger.py
"""
Swagger-specific serializers for documenting warehouse actions.
"""

from utils.CustomSerializer.custom_serializer import CustomSerializer
from apps.warehouse.documents import Warehouse


class ToggleActivationSwagger(CustomSerializer):
    """
    Empty payload - activation is toggled automatically.
    """
    class Meta:
        model = Warehouse
        fields = []


class ChangeNameSwagger(CustomSerializer):
    class Meta:
        model = Warehouse
        fields = ["name"]


class ChangeDescriptionSwagger(CustomSerializer):
    class Meta:
        model = Warehouse
        fields = ["description"]


class ChangeTypeSwagger(CustomSerializer):
    class Meta:
        model = Warehouse
        fields = ["is_production_warehouse"]