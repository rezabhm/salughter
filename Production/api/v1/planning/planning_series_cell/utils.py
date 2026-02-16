# api/v1/planning/planning_series_cell/utils.py
"""
Utility functions for PlanningSeriesCell field modification actions.

Currently allows all changes (no parent series link yet).
Can be extended to check parent PlanningSeries.is_finished when relationship is added.
"""

from django.http import JsonResponse
from rest_framework import status as http_status

from apps.planning.documents import PlanningSeriesCell
from utils.models_utils import get_model_object


SUCCESS_RESPONSE = {"message": "Operation completed successfully"}
NOT_FOUND_RESPONSE = {"message": "PlanningSeriesCell not found"}


def action_handler(
    user: str,
    slug_id: str,
    lookup_field: str,
    action_type: str,
    validated_data: dict,
    model=PlanningSeriesCell,
):
    """
    Central handler for field modification actions on PlanningSeriesCell.
    """
    obj = get_model_object(model, {lookup_field: slug_id})
    if not obj:
        return JsonResponse(NOT_FOUND_RESPONSE, status=http_status.HTTP_404_NOT_FOUND)

    try:
        if action_type == "change_priority":
            new_priority = validated_data.get("priority")
            if new_priority is not None:
                obj.priority = new_priority

        elif action_type == "change_import_type":
            new_type = validated_data.get("import_type")
            if new_type is not None:
                obj.import_type = new_type

        elif action_type == "change_import_id":
            new_id = validated_data.get("import_id")
            if new_id is not None:
                obj.import_id = new_id

        obj.save()

        return JsonResponse(SUCCESS_RESPONSE, status=http_status.HTTP_200_OK)

    except Exception:
        return JsonResponse(
            {"error": "An unexpected error occurred"},
            status=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
        )