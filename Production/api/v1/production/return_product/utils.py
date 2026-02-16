# api/v1/production/return_product/utils.py
"""
Utility functions for ReturnProduct actions.

Handles verification workflow and field modifications with validation.
"""

from django.http import JsonResponse
from rest_framework import status as http_status

from apps.production.documents import ReturnProduct
from apps.core.documents import CheckStatus, DateUser
from utils.models_utils import get_model_object

from .constants import ACTION_ALLOWED_VERIFICATION_STATUS, FIELD_CHANGE_ALLOWED_STATUS


SUCCESS_RESPONSE = {"message": "Operation completed successfully"}
NOT_FOUND_RESPONSE = {"message": "ReturnProduct not found"}
INVALID_STATE_RESPONSE = {"error": "This action is not allowed after verification"}


def _is_verified(obj: ReturnProduct) -> bool:
    return obj.verified.status if obj.verified else False


def _validate_action(obj: ReturnProduct, action_type: str) -> bool:
    verified = _is_verified(obj)

    if action_type == "verify":
        requested_status = True  # Default to verify
        action = "verify" if not verified else "unverify"
        allowed = ACTION_ALLOWED_VERIFICATION_STATUS.get(action, [])
        return verified in allowed
    elif action_type in FIELD_CHANGE_ALLOWED_STATUS:
        allowed = FIELD_CHANGE_ALLOWED_STATUS[action_type]
        return verified in allowed

    return False


def action_handler(
    user: str,
    slug_id: str,
    lookup_field: str,
    action_type: str,
    validated_data: dict,
    model=ReturnProduct,
):
    """
    Central handler for all actions on return products.
    """
    obj = get_model_object(model, {lookup_field: slug_id})
    if not obj:
        return JsonResponse(NOT_FOUND_RESPONSE, status=http_status.HTTP_404_NOT_FOUND)

    if not _validate_action(obj, action_type):
        return JsonResponse(INVALID_STATE_RESPONSE, status=http_status.HTTP_400_BAD_REQUEST)

    try:
        if action_type == "verify":
            requested_status = validated_data.get("status", True)
            description = validated_data.get("description", "")

            obj.verified = CheckStatus(
                status=requested_status,
                description=description,
                user_date=DateUser(user=user)
            )

            # Quality flags
            if "is_useful" in validated_data:
                obj.is_useful = validated_data["is_useful"]
            if "is_repack" in validated_data:
                obj.is_repack = validated_data["is_repack"]

        elif action_type == "change_return_type":
            obj.return_type = validated_data.get("return_type", obj.return_type)

        elif action_type == "change_receiver_unit":
            obj.receiver_delivery_unit = validated_data.get("receiver_delivery_unit", obj.receiver_delivery_unit)

        elif action_type == "change_useful_status":
            obj.is_useful = validated_data.get("is_useful", obj.is_useful)

        elif action_type == "change_repack_status":
            obj.is_repack = validated_data.get("is_repack", obj.is_repack)

        obj.save()

        return JsonResponse(SUCCESS_RESPONSE, status=http_status.HTTP_200_OK)

    except Exception:
        return JsonResponse(
            {"error": "An unexpected error occurred"},
            status=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
        )