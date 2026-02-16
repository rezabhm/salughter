# api/v1/poultry_cutting_production/export_product/utils.py
"""
Utility functions for PoultryCuttingExportProduct verification actions.

Handles verification/unverification with status validation and audit trail.
"""

from django.http import JsonResponse
from rest_framework import status as http_status

from apps.poultry_cutting_production.documents import PoultryCuttingExportProduct
from apps.core.documents import CheckStatus, DateUser
from utils.models_utils import get_model_object

from .constants import ACTION_ALLOWED_STATUS


SUCCESS_RESPONSE = {"message": "Operation completed successfully"}
NOT_FOUND_RESPONSE = {"message": "PoultryCuttingExportProduct not found"}
INVALID_STATE_RESPONSE = {"error": "This action is not allowed in current verification state"}


def _validate_action_status(obj: PoultryCuttingExportProduct, action_type: str, desired_status: bool) -> bool:
    """
    Validate if requested verification change is allowed.
    """
    current_status = obj.verified.status if obj.verified else False
    allowed_current_states = ACTION_ALLOWED_STATUS.get(action_type, [])
    return current_status in allowed_current_states and current_status != desired_status


def action_handler(
    user: str,
    slug_id: str,
    lookup_field: str,
    action_type: str,
    validated_data: dict,
    model=PoultryCuttingExportProduct,
):
    """
    Central handler for verification actions on export products.
    """
    obj = get_model_object(model, {lookup_field: slug_id})
    if not obj:
        return JsonResponse(NOT_FOUND_RESPONSE, status=http_status.HTTP_404_NOT_FOUND)

    # Extract requested status (True/False)
    requested_status = validated_data.get("status", True)
    description = validated_data.get("description", "")

    if action_type == "verify":
        if not _validate_action_status(obj, "verify", requested_status):
            return JsonResponse(INVALID_STATE_RESPONSE, status=http_status.HTTP_400_BAD_REQUEST)

        obj.verified = CheckStatus(
            status=requested_status,
            description=description,
            user_date=DateUser(user=user)
        )
        obj.save()

        return JsonResponse(
            {**SUCCESS_RESPONSE, "verified": requested_status},
            status=http_status.HTTP_200_OK
        )

    return JsonResponse(
        {"error": "Unknown action"},
        status=http_status.HTTP_400_BAD_REQUEST
    )