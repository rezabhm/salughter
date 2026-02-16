# api/v1/production/import_product/swagger.py
"""
Swagger-specific serializers for documenting import actions.
"""

from utils.CustomSerializer.custom_serializer import CustomSerializer
from apps.core.documents import CheckStatus, DateUser
from apps.production.documents import (
    FirstStepImportCar, SecondStepImportCar, ThirdStepImportCar,
    FourthStepImportCar, FifthStepImportCar, SixthStepImportCar, SeventhStepImportCar,
)


class StatusActionSwagger(CustomSerializer):
    class Meta:
        model = CheckStatus
        fields = ["status", "description"]


class FirstStepSwagger(CustomSerializer):
    class Meta:
        model = FirstStepImportCar
        fields = ["entrance_to_slaughter"]


class SecondStepSwagger(CustomSerializer):
    class Meta:
        model = SecondStepImportCar
        fields = ["full_weight", "source_weight", "cage_number", "product_number_per_cage"]


class ThirdStepSwagger(CustomSerializer):
    class Meta:
        model = ThirdStepImportCar
        fields = []


class FourthStepSwagger(CustomSerializer):
    class Meta:
        model = FourthStepImportCar
        fields = []


class FifthStepSwagger(CustomSerializer):
    class Meta:
        model = FifthStepImportCar
        fields = [
            "empty_weight", "transit_losses_weight", "transit_losses_number",
            "losses_weight", "losses_number", "fuel", "extra_description"
        ]


class SixthStepSwagger(CustomSerializer):
    class Meta:
        model = SixthStepImportCar
        fields = []


class SeventhStepSwagger(CustomSerializer):
    class Meta:
        model = SeventhStepImportCar
        fields = ["product_slaughter_number"]


class WarehouseStartFinishSwagger(CustomSerializer):
    class Meta:
        model = DateUser
        fields = []