# api/v1/warehouse/warehouse/utils.py
"""
Utility functions for Warehouse management actions.

Handles activation toggle and field updates with validation.
"""

from django.http import JsonResponse
from rest_framework import status as http_status

from apps.warehouse.documents import Warehouse
from utils.models_utils import get_model_object


SUCCESS_RESPONSE = {"message": "Operation completed successfully"}
NOT_FOUND_RESPONSE = {"message": "Warehouse not found"}
DUPLICATE_NAME_RESPONSE = {"error": "Warehouse name already exists"}


def action_handler(
    user: str,
    slug_id: str,
    lookup_field: str,
    action_type: str,
    validated_data: dict,
    model=Warehouse,
):
    """
    Central handler for all warehouse actions.
    """
    obj = get_model_object(model, {lookup_field: slug_id})
    if not obj:
        return JsonResponse(NOT_FOUND_RESPONSE, status=http_status.HTTP_404_NOT_FOUND)

    try:
        if action_type == "toggle_activation":
            obj.is_active = not obj.is_active

        elif action_type == "change_name":
            new_name = validated_data.get("name")
            if new_name and new_name != obj.name:
                # Check uniqueness
                if Warehouse.objects(name=new_name).first():
                    return JsonResponse(DUPLICATE_NAME_RESPONSE, status=http_status.HTTP_400_BAD_REQUEST)
                obj.name = new_name

        elif action_type == "change_description":
            obj.description = validated_data.get("description", obj.description)

        elif action_type == "change_type":
            new_type = validated_data.get("is_production_warehouse")
            if new_type is not None:
                obj.is_production_warehouse = new_type

        obj.save()

        return JsonResponse(
            {**SUCCESS_RESPONSE, "is_active": obj.is_active},
            status=http_status.HTTP_200_OK
        )

    except Exception:
        return JsonResponse(
            {"error": "An unexpected error occurred"},
            status=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
        )