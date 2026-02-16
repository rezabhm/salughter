# api/v1/poultry_cutting_production/production_series/utils.py
"""
Utility functions for PoultryCuttingProductionSeries workflow and field actions.

Handles status transitions (start/finish/restart) and field changes
with strict validation based on current status.
"""

from django.http import JsonResponse
from rest_framework import status as http_status

from apps.poultry_cutting_production.documents import PoultryCuttingProductionSeries
from apps.core.documents import DateUser
from utils.models_utils import get_model_object

from .constants import WORKFLOW_ACTION_ALLOWED_STATUS, FIELD_CHANGE_ALLOWED_STATUS


SUCCESS_RESPONSE = {"message": "Operation completed successfully"}
NOT_FOUND_RESPONSE = {"message": "PoultryCuttingProductionSeries not found"}
INVALID_STATE_RESPONSE = {"error": "Invalid operation for current production status"}


def _validate_action_status(obj: PoultryCuttingProductionSeries, action_type: str) -> bool:
    current_status = obj.status

    if action_type in WORKFLOW_ACTION_ALLOWED_STATUS:
        allowed = WORKFLOW_ACTION_ALLOWED_STATUS[action_type]
    elif action_type == "change_product_owner":
        allowed = FIELD_CHANGE_ALLOWED_STATUS.get("change_product_owner", [])
    else:
        return False

    return current_status in allowed


def action_handler(
    user: str,
    slug_id: str,
    lookup_field: str,
    action_type: str,
    validated_data: dict | None = None,
    model=PoultryCuttingProductionSeries,
):
    """
    Central handler for all actions on production series.
    """
    obj = get_model_object(model, {lookup_field: slug_id})
    if not obj:
        return JsonResponse(NOT_FOUND_RESPONSE, status=http_status.HTTP_404_NOT_FOUND)

    if not _validate_action_status(obj, action_type):
        return JsonResponse(INVALID_STATE_RESPONSE, status=http_status.HTTP_400_BAD_REQUEST)

    try:
        if action_type == "start":
            obj.start = DateUser(user=user)
            obj.status = "started"

        elif action_type == "finish":
            obj.finished = DateUser(user=user)
            obj.status = "finished"

        elif action_type == "restart":
            obj.start = DateUser(user=user)  # Update start time
            obj.status = "started"
            obj.finished = None  # Clear finish

        elif action_type == "change_product_owner":
            new_owner = validated_data.get("product_owner")
            if new_owner is not None:
                obj.product_owner = new_owner

        obj.save()

        return JsonResponse(
            {**SUCCESS_RESPONSE, "new_status": obj.status},
            status=http_status.HTTP_200_OK
        )

    except Exception:
        return JsonResponse(
            {"error": "An unexpected error occurred"},
            status=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
        )