# api/v1/sale/loaded_product/utils.py
"""
Utility functions for LoadedProduct modification actions.

Validates permissions based on parent TruckLoading level and performs safe updates.
"""

from django.http import JsonResponse
from rest_framework import status as http_status

from apps.sale.documents import LoadedProduct
from utils.models_utils import get_model_object

from .constants import ACTION_ALLOWED_LOADING_LEVEL


SUCCESS_RESPONSE = {"message": "Operation completed successfully"}
NOT_FOUND_RESPONSE = {"message": "LoadedProduct not found"}
INVALID_STATE_RESPONSE = {"error": "This change is not allowed at current loading stage"}


def _validate_action_permission(loaded_product: LoadedProduct, action_type: str) -> bool:
    """
    Check if action is allowed based on parent TruckLoading level.
    """
    if not loaded_product.car:
        return action_type in ["change_car"]  # Allow assigning if none

    truck = loaded_product.car
    if hasattr(truck, 'level'):
        current_level = truck.level
        allowed_levels = ACTION_ALLOWED_LOADING_LEVEL.get(action_type, [])
        return current_level in allowed_levels
    return False


def action_handler(
    user: str,
    slug_id: str,
    lookup_field: str,
    action_type: str,
    validated_data: dict,
    model=LoadedProduct,
):
    """
    Central handler for modification actions on LoadedProduct.
    """
    obj = get_model_object(model, {lookup_field: slug_id})
    if not obj:
        return JsonResponse(NOT_FOUND_RESPONSE, status=http_status.HTTP_404_NOT_FOUND)

    if not _validate_action_permission(obj, action_type):
        return JsonResponse(INVALID_STATE_RESPONSE, status=http_status.HTTP_400_BAD_REQUEST)

    try:
        if action_type == "change_product":
            obj.product = validated_data.get("product")
        elif action_type == "change_price":
            obj.price = validated_data.get("price")
        elif action_type == "change_pricing_basis":
            obj.is_weight_base = validated_data.get("is_weight_base", obj.is_weight_base)
        elif action_type == "change_car":
            obj.car = validated_data.get("car")

        obj.save()

        return JsonResponse(SUCCESS_RESPONSE, status=http_status.HTTP_200_OK)

    except Exception:
        return JsonResponse(
            {"error": "An unexpected error occurred"},
            status=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
        )