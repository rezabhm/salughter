# api/v1/orders/order/utils.py
"""
Utility functions for Order workflow actions.

Handles status validation, field updates, CheckStatus creation,
and consistent response generation. Mirrors ProductionOrder pattern
for maintainability and consistency across modules.
"""

from django.http import JsonResponse
from rest_framework import status as http_status

from apps.order.documents import Order
from apps.core.documents import CheckStatus, DateUser
from utils.models_utils import get_model_object

from .constants import ACTION_ALLOWED_STATUS


# Response templates
SUCCESS_RESPONSE = {"message": "Operation completed successfully"}
NOT_FOUND_RESPONSE = {"message": "Order not found"}
INVALID_STATE_RESPONSE = {"error": "Invalid operation for current order status"}


def _get_current_derived_status(obj: Order) -> str:
    """
    Derive current logical status from CheckStatus fields.
    """
    if obj.cancelled and obj.cancelled.status:
        return "cancelled"
    if obj.verified and obj.verified.status:
        return "verified"
    if obj.attachment_status and obj.attachment_status.status:
        return "attachment_confirmed"
    return "pending_attachment"


def _validate_action_status(current_status: str, action_type: str) -> bool:
    allowed = ACTION_ALLOWED_STATUS.get(action_type, [])
    return current_status in allowed


def action_handler(
    user: str,
    slug_id: str,
    lookup_field: str,
    action_type: str,
    validated_data: dict,
    model=Order,
):
    """
    Central handler for all custom actions on Order.

    Validates current state, performs updates, saves, and returns standardized response.
    """
    obj = get_model_object(model, {lookup_field: slug_id})
    if not obj:
        return JsonResponse(NOT_FOUND_RESPONSE, status=http_status.HTTP_404_NOT_FOUND)

    current_status = _get_current_derived_status(obj)

    if not _validate_action_status(current_status, action_type):
        return JsonResponse(INVALID_STATE_RESPONSE, status=http_status.HTTP_400_BAD_REQUEST)

    try:
        # Workflow status actions
        if action_type in ["attachment_status", "verified", "cancelled"]:
            action_status = validated_data.get("status", False)
            description = validated_data.get("description", "")

            check_status = CheckStatus(
                status=action_status,
                description=description,
                user_date=DateUser(user=user),
            )
            setattr(obj, action_type, check_status)

        # Field change actions
        elif action_type == "change_customer":
            obj.customer = validated_data.get("customer", obj.customer)
        elif action_type == "change_car":
            obj.car = validated_data.get("car")

        obj.save()

        new_status = _get_current_derived_status(obj)
        return JsonResponse(
            {**SUCCESS_RESPONSE, "new_status": new_status},
            status=http_status.HTTP_200_OK,
        )

    except Exception:
        return JsonResponse(
            {"error": "An unexpected error occurred"},
            status=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
        )