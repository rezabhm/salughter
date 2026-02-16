# api/v1/poultry_cutting_production/import_product/utils.py
"""
Utility functions for PoultryCuttingImportProduct workflow actions.

Handles verification and cancellation with strict status validation
and audit trail.
"""

from django.http import JsonResponse
from rest_framework import status as http_status

from apps.poultry_cutting_production.documents import PoultryCuttingImportProduct
from apps.core.documents import CheckStatus, DateUser
from utils.models_utils import get_model_object

from .constants import ACTION_ALLOWED_STATUS


SUCCESS_RESPONSE = {"message": "Operation completed successfully"}
NOT_FOUND_RESPONSE = {"message": "PoultryCuttingImportProduct not found"}
INVALID_STATE_RESPONSE = {"error": "This action is not allowed in current status"}


def _validate_action(obj: PoultryCuttingImportProduct, action_type: str, requested_status: bool) -> bool:
    """
    Validate if requested action is permitted.
    """
    if action_type == "verify":
        current = obj.verified.status if obj.verified else False
    elif action_type == "cancel":
        current = obj.cancelled.status if obj.cancelled else False
    else:
        return False

    allowed = ACTION_ALLOWED_STATUS.get(action_type, [])
    return current in allowed and current != requested_status


def action_handler(
    user: str,
    slug_id: str,
    lookup_field: str,
    action_type: str,
    validated_data: dict,
    model=PoultryCuttingImportProduct,
):
    """
    Central handler for verify/cancel actions on import products.
    """
    obj = get_model_object(model, {lookup_field: slug_id})
    if not obj:
        return JsonResponse(NOT_FOUND_RESPONSE, status=http_status.HTTP_404_NOT_FOUND)

    requested_status = validated_data.get("status", True)
    description = validated_data.get("description", "")

    if not _validate_action(obj, action_type, requested_status):
        return JsonResponse(INVALID_STATE_RESPONSE, status=http_status.HTTP_400_BAD_REQUEST)

    try:
        check_status = CheckStatus(
            status=requested_status,
            description=description,
            user_date=DateUser(user=user)
        )

        if action_type == "verify":
            obj.verified = check_status
        elif action_type == "cancel":
            obj.cancelled = check_status

        obj.save()

        return JsonResponse(
            {**SUCCESS_RESPONSE, action_type: requested_status},
            status=http_status.HTTP_200_OK
        )

    except Exception:
        return JsonResponse(
            {"error": "An unexpected error occurred"},
            status=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
        )