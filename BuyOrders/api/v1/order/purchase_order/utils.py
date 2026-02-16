# api/v1/orders/purchase_order/utils.py

"""
Utility functions for PurchaseOrder workflow actions.

Provides centralized business logic for multi-step approval, execution,
and lifecycle management with strict status validation and field updates.
Adjusted to match the actual document behavior: CheckStatus fields do not have a 'description' field.
"""

from django.http import JsonResponse
from rest_framework import status as http_status

from apps.orders.documents import PurchaseOrder
from apps.core.documents import CheckStatus, DateUser
from utils.models_utils import get_model_object
from .constants import PURCHASE_ORDER_STATUS as STATUS, ACTION_ALLOWED_STATUS


NOT_FOUND_RESPONSE = {"message": "PurchaseOrder not found"}
INVALID_STATE_RESPONSE = {"error": "Operation not allowed in current order status"}
INVALID_DATA_RESPONSE = {"error": "Invalid or missing required data"}


def _validate_action_allowed(current_status: str, action_type: str) -> bool:
    """
    Validate if the requested action is permitted based on the current status.

    Args:
        current_status (str): Current status of the PurchaseOrder.
        action_type (str): Action being requested.

    Returns:
        bool: True if allowed, False otherwise.
    """
    allowed_statuses = ACTION_ALLOWED_STATUS.get(action_type, [])
    return current_status in allowed_statuses


def _handle_checkstatus_action(obj: PurchaseOrder, field_name: str, validated_data: dict, user: str,
                              next_status_true: str, next_status_false: str):
    """
    Generic handler for CheckStatus-based workflow actions.

    Updates the specified CheckStatus field (only 'status' is used since 'description' does not exist)
    and transitions the main status accordingly.

    Args:
        obj (PurchaseOrder): The PurchaseOrder instance.
        field_name (str): Name of the CheckStatus field (e.g., 'approved_by_finance').
        validated_data (dict): Request payload containing 'status'.
        user (str): Username performing the action.
        next_status_true (str): Status if action is approved/successful.
        next_status_false (str): Status if action is rejected/failed.
    """
    action_status = validated_data.get('status', True)

    check_status = CheckStatus(
        status=action_status,
        user_date=DateUser(user=user)
    )
    setattr(obj, field_name, check_status)
    obj.status = next_status_true if action_status else next_status_false


def action_handler(user: str, slug_id: str, lookup_field: str, action_type: str, validated_data: dict, model=PurchaseOrder):
    """
    Central dispatcher for all custom workflow actions on PurchaseOrder.

    Performs object retrieval, status validation, field updates,
    persistence, and standardized response generation.

    Args:
        user (str): Username performing the action.
        slug_id (str): ID of the target PurchaseOrder.
        lookup_field (str): Lookup field (typically 'id').
        action_type (str): Type of action to perform.
        validated_data (dict): Cleaned request data.
        model: Mongoengine Document class (defaults to PurchaseOrder).

    Returns:
        JsonResponse: Success or error response.
    """
    obj = get_model_object(model, {lookup_field: slug_id})
    if not obj:
        return JsonResponse(NOT_FOUND_RESPONSE, status=http_status.HTTP_404_NOT_FOUND)

    try:
        if not _validate_action_allowed(obj.status, action_type):
            return JsonResponse(INVALID_STATE_RESPONSE, status=http_status.HTTP_400_BAD_REQUEST)

        if action_type == "approved_by_finance":
            _handle_checkstatus_action(
                obj, "approved_by_finance", validated_data, user,
                STATUS["PENDING_PURCHASER"], STATUS["REJECTED_FINANCE"]
            )

        elif action_type == "approved_by_purchaser":
            _handle_checkstatus_action(
                obj, "approved_by_purchaser", validated_data, user,
                STATUS["PENDING_PURCHASED"], STATUS["REJECTED_PURCHASER"]
            )
            if validated_data.get('estimated_price') is not None:
                obj.estimated_price = validated_data['estimated_price']
            if validated_data.get('planned_purchase_date') is not None:
                obj.planned_purchase_date = validated_data['planned_purchase_date']

        elif action_type == "purchased":
            _handle_checkstatus_action(
                obj, "purchased", validated_data, user,
                STATUS["PENDING_RECEIVED"], STATUS["PURCHASED_FAILED"]
            )
            if validated_data.get('final_price') is not None:
                obj.final_price = validated_data['final_price']

        elif action_type == "received":
            _handle_checkstatus_action(
                obj, "received", validated_data, user,
                STATUS["ADD_TO_FACTOR"], STATUS["RECEIVED_FAILED"]
            )
            if validated_data.get('have_factor') is not None:
                obj.have_factor = validated_data['have_factor']

        elif action_type == "done":
            obj.done = CheckStatus(
                status=True,
                user_date=DateUser(user=user)
            )
            obj.status = STATUS["DONE"]

        elif action_type == "cancelled":
            obj.cancelled = CheckStatus(
                status=True,
                user_date=DateUser(user=user)
            )
            obj.status = STATUS["CANCELLED"]

        else:
            raise ValueError("Unknown action type")

        obj.save()
        return JsonResponse(
            {"message": "Operation completed successfully", "new_status": obj.status},
            status=http_status.HTTP_200_OK
        )

    except ValueError as e:
        return JsonResponse({"error": str(e)}, status=http_status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return JsonResponse(
            {"error": "An unexpected error occurred"},
            status=http_status.HTTP_500_INTERNAL_SERVER_ERROR
        )