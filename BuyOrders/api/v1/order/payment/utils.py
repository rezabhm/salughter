# api/v1/orders/payment/utils.py

"""
Utility functions for Payment workflow actions.

Centralizes business logic for custom operations including
payment confirmation, cancellation, refund, and invoice linking
with comprehensive validation and error handling.
"""

from django.http import JsonResponse
from rest_framework import status as http_status

from apps.orders.documents import Payment, Invoice
from utils.models_utils import get_model_object
from .constant import ACTION_ALLOWED_STATUS


SUCCESS_RESPONSE = {"message": "Operation completed successfully"}
NOT_FOUND_RESPONSE = {"message": "Payment not found"}
INVALID_STATE_RESPONSE = {"error": "Operation not allowed in current payment state"}
INVOICE_NOT_FOUND = {"error": "Specified invoice does not exist"}
PAYMENT_ALREADY_LINKED = {"error": "This payment is already linked to an invoice"}
INVOICE_ALREADY_PAID = {"error": "The target invoice is already marked as paid"}


def _get_payment_status(obj: Payment) -> str:
    """
    Derive implicit status from payment fields.

    Args:
        obj (Payment): The Payment instance.

    Returns:
        str: Derived status ('pending' by default).
    """
    # Currently no explicit status field; all new payments are pending
    # Can be extended if a status field is added later
    return "pending"


def _validate_action_allowed(current_status: str, action_type: str) -> bool:
    """
    Validate whether the requested action is permitted in the current status.

    Args:
        current_status (str): Current derived status.
        action_type (str): Action being requested.

    Returns:
        bool: True if allowed, False otherwise.
    """
    allowed = ACTION_ALLOWED_STATUS.get(action_type, [])
    return current_status in allowed


def action_handler(user: str, slug_id: str, lookup_field: str, action_type: str, validated_data: dict, model=Payment):
    """
    Unified dispatcher for all custom actions on Payment documents.

    Handles retrieval, validation, execution, and response generation
    for workflow-related operations.

    Args:
        user (str): Username performing the action.
        slug_id (str): ID of the target Payment.
        lookup_field (str): Lookup field (typically 'id').
        action_type (str): Type of action to execute.
        validated_data (dict): Cleaned request data.
        model: Mongoengine Document class (defaults to Payment).

    Returns:
        JsonResponse: Standardized success or error response.
    """
    obj = get_model_object(model, {lookup_field: slug_id})
    if not obj:
        return JsonResponse(NOT_FOUND_RESPONSE, status=http_status.HTTP_404_NOT_FOUND)

    current_status = _get_payment_status(obj)

    try:
        if not _validate_action_allowed(current_status, action_type):
            return JsonResponse(INVALID_STATE_RESPONSE, status=http_status.HTTP_400_BAD_REQUEST)

        if action_type == "confirm_payment":
            # In a real system, this might integrate with a payment gateway
            # Here we simply acknowledge confirmation
            return JsonResponse({"message": "Payment confirmed successfully"}, status=http_status.HTTP_200_OK)

        elif action_type == "cancel_payment":
            # Optionally reverse any temporary holds
            return JsonResponse({"message": "Payment cancelled successfully"}, status=http_status.HTTP_200_OK)

        elif action_type == "refund_payment":
            # In production, trigger refund via payment provider
            return JsonResponse({"message": "Payment refunded successfully"}, status=http_status.HTTP_200_OK)

        elif action_type == "attach_to_invoice":
            invoice_id = validated_data.get("invoice")
            if not invoice_id:
                return JsonResponse({"error": "Invoice ID is required"}, status=http_status.HTTP_400_BAD_REQUEST)

            if obj.invoice:
                return JsonResponse(PAYMENT_ALREADY_LINKED, status=http_status.HTTP_400_BAD_REQUEST)

            invoice_obj = get_model_object(Invoice, {"id": invoice_id})
            if not invoice_obj:
                return JsonResponse(INVOICE_NOT_FOUND, status=http_status.HTTP_404_NOT_FOUND)

            # Optional business rule: prevent linking to already paid invoices
            if invoice_obj.is_paid:
                return JsonResponse(INVOICE_ALREADY_PAID, status=http_status.HTTP_400_BAD_REQUEST)

            obj.invoice = invoice_obj
            obj.save()

            # Optionally auto-mark invoice as paid if full amount covered
            # This can be extended based on business requirements

            return JsonResponse(
                {"message": "Payment successfully linked to invoice"},
                status=http_status.HTTP_200_OK
            )

        else:
            raise ValueError("Unknown action type")

    except Exception as e:
        return JsonResponse(
            {"error": "An unexpected error occurred"},
            status=http_status.HTTP_500_INTERNAL_SERVER_ERROR
        )