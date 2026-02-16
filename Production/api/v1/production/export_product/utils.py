# api/v1/production/export_product/utils.py
"""
Utility functions for ExportProduct workflow and field actions.

Handles verification/unverification and field changes with validation.
"""

from django.http import JsonResponse
from rest_framework import status as http_status

from apps.production.documents import ExportProduct
from apps.core.documents import CheckStatus, DateUser
from utils.models_utils import get_model_object

from .constants import ACTION_ALLOWED_VERIFICATION_STATUS, FIELD_CHANGE_ALLOWED_STATUS


SUCCESS_RESPONSE = {"message": "Operation completed successfully"}
NOT_FOUND_RESPONSE = {"message": "ExportProduct not found"}
INVALID_STATE_RESPONSE = {"error": "This action is not allowed after verification"}


def _is_verified(obj: ExportProduct) -> bool:
    return obj.is_verified_by_receiver_delivery_unit_user.status if obj.is_verified_by_receiver_delivery_unit_user else False


def _validate_action(obj: ExportProduct, action_type: str) -> bool:
    verified = _is_verified(obj)

    if action_type in ACTION_ALLOWED_VERIFICATION_STATUS:
        action = "verify" if action_type == "verify" and not verified else "unverify" if action_type == "verify" and verified else action_type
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
    model=ExportProduct,
):
    """
    Central handler for all actions on export products.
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

            obj.is_verified_by_receiver_delivery_unit_user = CheckStatus(
                status=requested_status,
                description=description,
                user_date=DateUser(user=user)
            )

        elif action_type == "change_receiver_unit":
            obj.receiver_delivery_unit = validated_data.get("receiver_delivery_unit", obj.receiver_delivery_unit)

        elif action_type == "change_product":
            obj.product = validated_data.get("product", obj.product)

        elif action_type == "change_product_information":
            info_data = validated_data.get("product_information", {})
            if "weight" in info_data:
                obj.product_information.weight = info_data["weight"]
            if "number" in info_data:
                obj.product_information.number = info_data["number"]

        obj.save()

        return JsonResponse(SUCCESS_RESPONSE, status=http_status.HTTP_200_OK)

    except Exception:
        return JsonResponse(
            {"error": "An unexpected error occurred"},
            status=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
        )