# api/v1/warehouse/transaction/utils.py
"""
Utility functions for Transaction workflow and field actions.

Handles verification with warehouse status check and pre-verification modifications.
"""

from django.http import JsonResponse
from rest_framework import status as http_status

from apps.warehouse.documents import Transaction
from apps.core.documents import CheckStatus, DateUser
from utils.models_utils import get_model_object

from .constants import ACTION_ALLOWED_VERIFICATION_STATUS, FIELD_CHANGE_ALLOWED_STATUS


SUCCESS_RESPONSE = {"message": "Operation completed successfully"}
NOT_FOUND_RESPONSE = {"message": "Transaction not found"}
INACTIVE_WAREHOUSE_RESPONSE = {"error": "Cannot verify transaction: warehouse is inactive"}
INVALID_STATE_RESPONSE = {"error": "This action is not allowed in current status"}


def _is_verified(obj: Transaction) -> bool:
    return obj.is_verified.status if obj.is_verified else False


def _validate_action(obj: Transaction, action_type: str) -> bool:
    verified = _is_verified(obj)

    if action_type == "verify":
        requested_status = True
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
    model=Transaction,
):
    """
    Central handler for all transaction actions.
    """
    obj = get_model_object(model, {lookup_field: slug_id})
    if not obj:
        return JsonResponse(NOT_FOUND_RESPONSE, status=http_status.HTTP_404_NOT_FOUND)

    try:
        if action_type == "verify":
            requested_status = validated_data.get("status", True)
            description = validated_data.get("description", "")

            if not _validate_action(obj, "verify"):
                return JsonResponse(INVALID_STATE_RESPONSE, status=http_status.HTTP_400_BAD_REQUEST)

            # Special check: warehouse must be active for verification
            if requested_status and not obj.inventory.warehouse.is_active:
                return JsonResponse(INACTIVE_WAREHOUSE_RESPONSE, status=http_status.HTTP_400_BAD_REQUEST)

            obj.is_verified = CheckStatus(
                status=requested_status,
                description=description,
                user_date=DateUser(user=user)
            )

        elif action_type == "change_quantity":
            new_weight = validated_data.get("weight")
            new_number = validated_data.get("number")

            if new_weight is not None and new_weight >= 0:
                obj.quantity.weight = new_weight
            if new_number is not None and new_number >= 0:
                obj.quantity.number = new_number

        elif action_type == "change_storage_location":
            obj.storage_location = validated_data.get("storage_location", obj.storage_location)

        elif action_type == "add_description":
            obj.description = validated_data.get("description", obj.description)

        obj.save()

        return JsonResponse(SUCCESS_RESPONSE, status=http_status.HTTP_200_OK)

    except Exception:
        return JsonResponse(
            {"error": "An unexpected error occurred"},
            status=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
        )