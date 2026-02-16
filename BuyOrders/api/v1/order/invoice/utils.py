# api/v1/orders/invoice/utils.py

"""
Utility functions for Invoice workflow actions.

Handles business logic for custom operations such as linking purchase orders,
updating payment status, and invoice cancellation with proper validation
and atomic-like behavior where possible.
"""

from django.http import JsonResponse
from rest_framework import status as http_status

from apps.orders.documents import Invoice, PurchaseOrder
from utils.models_utils import get_model_object
from .constants import ACTION_ALLOWED_STATUS


SUCCESS_RESPONSE = {"message": "Operation completed successfully"}
NOT_FOUND_RESPONSE = {"message": "Invoice not found"}
INVALID_STATE_RESPONSE = {"error": "Operation not allowed in current invoice state"}
PURCHASE_ORDER_NOT_FOUND = lambda po_id: {"error": f"PurchaseOrder with ID {po_id} does not exist"}
PURCHASE_ORDER_ALREADY_LINKED = lambda po_id: {"error": f"PurchaseOrder with ID {po_id} is already linked to this invoice"}
NO_PURCHASE_ORDERS_PROVIDED = {"error": "No PurchaseOrder IDs provided in request"}


def _validate_action_allowed(current_status: str, action_type: str) -> bool:
    """
    Check if the requested action is permitted based on the current invoice status.

    Args:
        current_status (str): Current implicit status derived from invoice fields.
        action_type (str): The action being requested.

    Returns:
        bool: True if allowed, False otherwise.
    """
    allowed_statuses = ACTION_ALLOWED_STATUS.get(action_type, [])
    return current_status in allowed_statuses


def _get_invoice_status(obj: Invoice) -> str:
    """
    Derive implicit status from invoice fields for validation purposes.

    Args:
        obj (Invoice): The Invoice instance.

    Returns:
        str: Derived status string.
    """
    if obj.is_paid:
        return "paid"
    return "issued" if obj.product_list else "draft"


def action_handler(user: str, slug_id: str, lookup_field: str, action_type: str, validated_data: dict, model=Invoice):
    """
    Central dispatcher for all custom actions on Invoice documents.

    Performs object retrieval, status validation, action execution,
    and standardized response generation.

    Args:
        user (str): Username performing the action.
        slug_id (str): Identifier of the target Invoice.
        lookup_field (str): Field used for lookup (typically 'id').
        action_type (str): Type of custom action to perform.
        validated_data (dict): Cleaned request payload.
        model: Mongoengine Document class (defaults to Invoice).

    Returns:
        JsonResponse: Standardized success or error response.
    """
    obj = get_model_object(model, {lookup_field: slug_id})
    if not obj:
        return JsonResponse(NOT_FOUND_RESPONSE, status=http_status.HTTP_404_NOT_FOUND)

    current_status = _get_invoice_status(obj)

    try:
        if not _validate_action_allowed(current_status, action_type):
            return JsonResponse(INVALID_STATE_RESPONSE, status=http_status.HTTP_400_BAD_REQUEST)

        if action_type == "add_purchase_orders":
            po_ids = validated_data.get("product_list", [])
            if not po_ids:
                return JsonResponse(NO_PURCHASE_ORDERS_PROVIDED, status=http_status.HTTP_400_BAD_REQUEST)

            current_po_ids = {str(po.id) for po in obj.product_list}

            for po_id in po_ids:
                po_obj = get_model_object(PurchaseOrder, {"id": po_id})
                if not po_obj:
                    return JsonResponse(PURCHASE_ORDER_NOT_FOUND(po_id), status=http_status.HTTP_404_NOT_FOUND)
                if str(po_id) in current_po_ids:
                    return JsonResponse(PURCHASE_ORDER_ALREADY_LINKED(po_id), status=http_status.HTTP_400_BAD_REQUEST)

            # Perform linking and update have_factor flag
            for po_id in po_ids:
                po_obj = get_model_object(PurchaseOrder, {"id": po_id})
                obj.product_list.append(po_obj)
                po_obj.have_factor = True
                po_obj.save()

            obj.save()
            return JsonResponse(
                {"message": "Purchase orders successfully added to invoice"},
                status=http_status.HTTP_200_OK
            )

        elif action_type == "mark_as_paid":
            obj.is_paid = True
            obj.save()
            return JsonResponse({"message": "Invoice marked as paid"}, status=http_status.HTTP_200_OK)

        elif action_type == "mark_as_unpaid":
            obj.is_paid = False
            obj.save()
            return JsonResponse({"message": "Invoice marked as unpaid"}, status=http_status.HTTP_200_OK)

        elif action_type == "cancel_invoice":
            obj.product_list = []  # Optional: detach linked POs
            obj.is_paid = False
            # Consider adding a cancelled flag if needed in future
            obj.save()
            return JsonResponse({"message": "Invoice cancelled successfully"}, status=http_status.HTTP_200_OK)

        else:
            raise ValueError("Unknown action type")

    except Exception as e:
        return JsonResponse(
            {"error": "An unexpected error occurred"},
            status=http_status.HTTP_500_INTERNAL_SERVER_ERROR
        )