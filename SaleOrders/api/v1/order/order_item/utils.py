# api/v1/orders/order_item/utils.py
"""
Utility functions for OrderItem field modification actions.

Centralizes business logic for safe field updates with consistent responses.
Follows the same pattern as ProductionOrder and Order for maintainability.
"""

from django.http import JsonResponse
from rest_framework import status as http_status

from apps.order.documents import OrderItem
from utils.models_utils import get_model_object


SUCCESS_RESPONSE = {"message": "Operation completed successfully"}
NOT_FOUND_RESPONSE = {"message": "OrderItem not found"}


def action_handler(
    user: str,
    slug_id: str,
    lookup_field: str,
    action_type: str,
    validated_data: dict,
    model=OrderItem,
):
    """
    Handler for field modification actions on OrderItem.
    """
    obj = get_model_object(model, {lookup_field: slug_id})
    if not obj:
        return JsonResponse(NOT_FOUND_RESPONSE, status=http_status.HTTP_404_NOT_FOUND)

    try:
        if action_type == "change_product":
            obj.product = validated_data.get("product", obj.product)
        elif action_type == "change_quantity":
            obj.number = validated_data.get("number", obj.number)
        elif action_type == "change_weight":
            obj.weight = validated_data.get("weight", obj.weight)

        obj.save()

        return JsonResponse(SUCCESS_RESPONSE, status=http_status.HTTP_200_OK)

    except Exception:
        return JsonResponse(
            {"error": "An unexpected error occurred"},
            status=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
        )