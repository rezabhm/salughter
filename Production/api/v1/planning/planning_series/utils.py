# api/v1/planning/planning_series/utils.py
"""
Utility functions for PlanningSeries workflow actions.

Handles status validation, updates, and standardized responses.
"""

from django.http import JsonResponse
from rest_framework import status as http_status

from apps.planning.documents import PlanningSeries
from utils.models_utils import get_model_object

from .constants import ACTION_ALLOWED_STATUS


SUCCESS_RESPONSE = {"message": "Operation completed successfully"}
NOT_FOUND_RESPONSE = {"message": "PlanningSeries not found"}
ALREADY_FINISHED_RESPONSE = {"error": "Planning series is already finished"}


def _validate_action_status(obj: PlanningSeries, action_type: str) -> bool:
    """
    Validate if action is allowed based on current is_finished flag.
    """
    allowed_values = ACTION_ALLOWED_STATUS.get(action_type, [])
    return obj.is_finished in allowed_values


def action_handler(
    user: str,
    slug_id: str,
    lookup_field: str,
    action_type: str,
    validated_data: dict | None = None,
    model=PlanningSeries,
):
    """
    Central handler for all actions on PlanningSeries.
    """
    obj = get_model_object(model, {lookup_field: slug_id})
    if not obj:
        return JsonResponse(NOT_FOUND_RESPONSE, status=http_status.HTTP_404_NOT_FOUND)

    if not _validate_action_status(obj, action_type):
        return JsonResponse(ALREADY_FINISHED_RESPONSE, status=http_status.HTTP_400_BAD_REQUEST)

    try:
        if action_type == "finished":
            obj.is_finished = True
            obj.save()

        return JsonResponse(
            {**SUCCESS_RESPONSE, "is_finished": obj.is_finished},
            status=http_status.HTTP_200_OK
        )

    except Exception:
        return JsonResponse(
            {"error": "An unexpected error occurred"},
            status=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
        )