# api/v1/sale/truck_loading/utils.py
"""
Utility functions for TruckLoading workflow and field modification actions.

Centralizes all business logic for level transitions, weight recording,
cancellation, and safe field updates with strict level-based validation.
"""

from django.http import JsonResponse
from rest_framework import status as http_status

from apps.sale.documents import TruckLoading, CarWeight
from apps.core.documents import DateUser, CheckStatus
from utils.models_utils import get_model_object

from .constants import (
    WORKFLOW_ACTION_ALLOWED_LEVEL,
    FIELD_CHANGE_ALLOWED_LEVEL,
    TRUCK_LOADING_LEVELS,
)


SUCCESS_RESPONSE = {"message": "Operation completed successfully"}
NOT_FOUND_RESPONSE = {"message": "TruckLoading not found"}
INVALID_LEVEL_RESPONSE = {"error": "This action is not allowed at the current loading level"}


def _validate_action_level(obj: TruckLoading, action_type: str) -> bool:
    """
    Validate if action is permitted based on current level.
    """
    current_level = obj.level

    if action_type in WORKFLOW_ACTION_ALLOWED_LEVEL:
        allowed = WORKFLOW_ACTION_ALLOWED_LEVEL[action_type]
    elif action_type.startswith("change_"):
        allowed = FIELD_CHANGE_ALLOWED_LEVEL.get(action_type, [])
    else:
        return False

    return current_level in allowed


def action_handler(
    user: str,
    slug_id: str,
    lookup_field: str,
    action_type: str,
    validated_data: dict,
    model=TruckLoading,
):
    """
    Central handler for all actions on TruckLoading.
    """
    obj = get_model_object(model, {lookup_field: slug_id})
    if not obj:
        return JsonResponse(NOT_FOUND_RESPONSE, status=http_status.HTTP_404_NOT_FOUND)

    if not _validate_action_level(obj, action_type):
        return JsonResponse(INVALID_LEVEL_RESPONSE, status=http_status.HTTP_400_BAD_REQUEST)

    try:
        # Workflow transition actions
        if action_type == "first_weighting":
            weight = validated_data.get("weight")
            if weight is None:
                return JsonResponse({"error": "Weight is required"}, status=http_status.HTTP_400_BAD_REQUEST)
            obj.first_weight = CarWeight(weight=weight, date=DateUser(user=user))
            obj.level = TRUCK_LOADING_LEVELS["FIRST_WEIGHTING"]

        elif action_type == "last_weighting":
            weight = validated_data.get("weight")
            if weight is None:
                return JsonResponse({"error": "Weight is required"}, status=http_status.HTTP_400_BAD_REQUEST)
            obj.last_weight = CarWeight(weight=weight, date=DateUser(user=user))
            obj.level = TRUCK_LOADING_LEVELS["LAST_WEIGHTING"]

        elif action_type == "exit":
            exit_date = validated_data.get("date")
            obj.exit_date = DateUser(user=user, date=exit_date)
            obj.level = TRUCK_LOADING_LEVELS["EXIT"]

        elif action_type == "cancel":
            description = validated_data.get("description", "")
            obj.is_cancelled = CheckStatus(
                status=True,
                description=description,
                user_date=DateUser(user=user)
            )
            obj.level = TRUCK_LOADING_LEVELS["CANCEL"]

        # Field change actions
        elif action_type == "change_car":
            obj.car = validated_data.get("car")
        elif action_type == "change_buyer":
            obj.buyer = validated_data.get("buyer", obj.buyer)

        obj.save()

        return JsonResponse(
            {**SUCCESS_RESPONSE, "new_level": obj.level},
            status=http_status.HTTP_200_OK
        )

    except Exception:
        return JsonResponse(
            {"error": "An unexpected error occurred"},
            status=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
        )