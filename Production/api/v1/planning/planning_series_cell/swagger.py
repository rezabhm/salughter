# api/v1/planning/planning_series_cell/swagger.py
"""
Swagger-specific serializers for documenting PlanningSeriesCell modification actions.
"""

from utils.CustomSerializer.custom_serializer import CustomSerializer
from apps.planning.documents import PlanningSeriesCell


class ChangePrioritySwagger(CustomSerializer):
    class Meta:
        model = PlanningSeriesCell
        fields = ["priority"]


class ChangeImportTypeSwagger(CustomSerializer):
    class Meta:
        model = PlanningSeriesCell
        fields = ["import_type"]


class ChangeImportIdSwagger(CustomSerializer):
    class Meta:
        model = PlanningSeriesCell
        fields = ["import_id"]