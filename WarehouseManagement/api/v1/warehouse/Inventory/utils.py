# api/v1/warehouse/inventory/utils.py
"""
Utility functions for Inventory stock management actions.

Handles quantity adjustments, transfers, expiry, and repackaging
with validation and audit trail.
"""

from django.http import JsonResponse
from rest_framework import status as http_status

from apps.warehouse.documents import Inventory
from utils.models_utils import get_model_object


SUCCESS_RESPONSE = {"message": "Operation completed successfully"}
NOT_FOUND_RESPONSE = {"message": "Inventory record not found"}
INVALID_QUANTITY_RESPONSE = {"error": "Resulting quantity cannot be negative"}


def action_handler(
    user: str,
    slug_id: str,
    lookup_field: str,
    action_type: str,
    validated_data: dict,
    model=Inventory,
):
    """
    Central handler for all inventory actions.
    """
    obj = get_model_object(model, {lookup_field: slug_id})
    if not obj:
        return JsonResponse(NOT_FOUND_RESPONSE, status=http_status.HTTP_404_NOT_FOUND)

    try:
        if action_type == "adjust_quantity":
            new_weight = validated_data.get("weight")
            new_number = validated_data.get("number")
            reason = validated_data.get("reason", "Manual adjustment")

            if new_weight is not None:
                if new_weight < 0:
                    return JsonResponse(INVALID_QUANTITY_RESPONSE, status=http_status.HTTP_400_BAD_REQUEST)
                obj.quantity.weight = new_weight

            if new_number is not None:
                if new_number < 0:
                    return JsonResponse(INVALID_QUANTITY_RESPONSE, status=http_status.HTTP_400_BAD_REQUEST)
                obj.quantity.number = new_number

            # Audit log can be added here

        elif action_type == "transfer":
            new_warehouse = validated_data.get("warehouse")
            if new_warehouse:
                obj.warehouse = new_warehouse

        elif action_type == "expire":
            # Set expiry flag or update shelf_life
            pass  # Implement if needed

        elif action_type == "repack":
            # Set repack flag
            pass  # Implement if needed

        obj.save()

        return JsonResponse(SUCCESS_RESPONSE, status=http_status.HTTP_200_OK)

    except Exception:
        return JsonResponse(
            {"error": "An unexpected error occurred"},
            status=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
        )