# api/v1/sale/truck_loading/swagger.py
"""
Swagger-specific serializers for documenting TruckLoading actions.
"""

from utils.CustomSerializer.custom_serializer import CustomSerializer
from apps.sale.documents import TruckLoading, CarWeight
from apps.core.documents import DateUser, CheckStatus


class FirstWeightingSwagger(CustomSerializer):
    class Meta:
        model = CarWeight
        fields = ["weight"]


class LastWeightingSwagger(CustomSerializer):
    class Meta:
        model = CarWeight
        fields = ["weight"]


class ExitSwagger(CustomSerializer):
    class Meta:
        model = DateUser
        fields = ["date"]


class CancelSwagger(CustomSerializer):
    class Meta:
        model = CheckStatus
        fields = ["status", "description"]


class ChangeCarSwagger(CustomSerializer):
    class Meta:
        model = TruckLoading
        fields = ["car"]


class ChangeBuyerSwagger(CustomSerializer):
    class Meta:
        model = TruckLoading
        fields = ["buyer"]