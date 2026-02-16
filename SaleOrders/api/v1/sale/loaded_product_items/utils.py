# api/v1/sale/loaded_product_item/utils.py
"""
Utility functions for LoadedProductItem modification actions.

Validates changes based on the current TruckLoading level via the parent LoadedProduct.
"""

from django.http import JsonResponse
from rest_framework import status as http_status

from apps.sale.documents import LoadedProductItem, LoadedProduct
from utils.models_utils import get_model_object

from .constants import ACTION_ALLOWED_LOADING_LEVEL


SUCCESS_RESPONSE = {"message": "Operation completed successfully"}
NOT_FOUND_RESPONSE = {"message": "LoadedProductItem not found"}
INVALID_STATE_RESPONSE = {"error": "Modification not allowed after first weighing"}


def _get_parent_truck_level(item: LoadedProductItem) -> str | None:
    """
    Retrieve the current level of the grandparent TruckLoading.
    """
    if not item.loaded_product or not item.loaded_product.car:
        return None
    return item.loaded_product.car.level


def _validate_action_permission(item: LoadedProductItem, action_type: str) -> bool:
    current_level = _get_parent_truck_level(item)
    if current_level is None:
        return False
    allowed_levels = ACTION_ALLOWED_LOADING_LEVEL.get(action_type, [])
    return current_level in allowed_levels


def action_handler(
    user: str,
    slug_id: str,
    lookup_field: str,
    action_type: str,
    validated_data: dict,
    model=LoadedProductItem,
):
    """
    Central handler for modification actions on LoadedProductItem.
    """
    obj = get_model_object(model, {lookup_field: slug_id})
    if not obj:
        return JsonResponse(NOT_FOUND_RESPONSE, status=http_status.HTTP_404_NOT_FOUND)

    if not _validate_action_permission(obj, action_type):
        return JsonResponse(INVALID_STATE_RESPONSE, status=http_status.HTTP_400_BAD_REQUEST)

    try:
        if action_type == "change_weight":
            obj.weight = validated_data.get("weight", obj.weight)
        elif action_type == "change_quantity":
            obj.number = validated_data.get("number", obj.number)

        obj.save()

        return JsonResponse(SUCCESS_RESPONSE, status=http_status.HTTP_200_OK)

    except Exception:
        return JsonResponse(
            {"error": "An unexpected error occurred"},
            status=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
        )