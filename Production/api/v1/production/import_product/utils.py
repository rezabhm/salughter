# api/v1/production/import_product/utils.py
"""
Utility functions for ImportProduct and ImportProductFromWareHouse workflow actions.

Handles 7-step progression, status changes, and warehouse production timing.
"""

from django.http import JsonResponse
from rest_framework import status as http_status
import mongoengine as mongo
from apps.production.documents import (
    ImportProduct, ImportProductFromWareHouse,
    FirstStepImportCar, SecondStepImportCar, ThirdStepImportCar,
    FourthStepImportCar, FifthStepImportCar, SixthStepImportCar, SeventhStepImportCar,
)
from apps.core.documents import CheckStatus, DateUser
from utils.models_utils import get_model_object

from .constants import STEP_TRANSITION_ALLOWED_LEVEL, STATUS_ACTION_ALLOWED


SUCCESS_RESPONSE = {"message": "Operation completed successfully"}
NOT_FOUND_RESPONSE = {"message": "Object not found"}
INVALID_STEP_RESPONSE = {"error": "Cannot perform this step - incorrect current level"}
INVALID_STATUS_RESPONSE = {"error": "Invalid status transition"}


# Mapping of step number to embedded model and attribute
STEP_MAPPING = {
    1: {"model": FirstStepImportCar, "attr": "first_step"},
    2: {"model": SecondStepImportCar, "attr": "second_step"},
    3: {"model": ThirdStepImportCar, "attr": "third_step"},
    4: {"model": FourthStepImportCar, "attr": "fourth_step"},
    5: {"model": FifthStepImportCar, "attr": "fifth_step"},
    6: {"model": SixthStepImportCar, "attr": "sixth_step"},
    7: {"model": SeventhStepImportCar, "attr": "seventh_step"},
}


def _validate_step_transition(obj: ImportProduct, target_step: int) -> bool:
    current_level = obj.level or 0
    allowed_previous = STEP_TRANSITION_ALLOWED_LEVEL.get(target_step, [])
    return current_level in allowed_previous


def _validate_status_action(obj, field_name: str, requested_status: bool) -> bool:
    current_status = getattr(obj, field_name).status if getattr(obj, field_name) else False
    action = "set" if requested_status else "unset"
    allowed = STATUS_ACTION_ALLOWED.get(field_name, [])
    return current_status in allowed and current_status != requested_status


def action_handler(
    user: str,
    slug_id: str,
    lookup_field: str,
    action_type: str,
    validated_data: dict,
    model=ImportProduct,
):
    """
    Central handler for all import actions.
    """
    obj = get_model_object(model, {lookup_field: slug_id})
    if not obj:
        return JsonResponse(NOT_FOUND_RESPONSE, status=http_status.HTTP_404_NOT_FOUND)

    try:
        # Step progression actions
        if action_type.isdigit():
            step = int(action_type)
            if not _validate_step_transition(obj, step):
                return JsonResponse(INVALID_STEP_RESPONSE, status=http_status.HTTP_400_BAD_REQUEST)

            step_info = STEP_MAPPING[step]
            embedded = step_info["model"]()

            # Fill user_date fields automatically
            for field in dir(embedded):
                if isinstance(getattr(embedded.__class__, field, None), mongo.EmbeddedDocumentField):
                    if "date" in field.lower():
                        setattr(embedded, field, DateUser(user=user))

            # Fill provided data
            for key, value in validated_data.items():
                if hasattr(embedded, key):
                    setattr(embedded, key, value)

            setattr(obj, step_info["attr"], embedded)
            obj.level = step
            obj.save()

            return JsonResponse(
                {**SUCCESS_RESPONSE, "current_level": step},
                status=http_status.HTTP_200_OK
            )

        # Status actions (planned, verify, cancel)
        elif action_type in ["is_planned", "is_verified", "is_cancelled"]:
            field_map = {
                "is_planned": "is_planned",
                "is_verified": "is_verified",
                "is_cancelled": "is_cancelled",
            }
            field_name = field_map[action_type]

            requested_status = validated_data.get("status", True)
            description = validated_data.get("description", "")

            if not _validate_status_action(obj, field_name, requested_status):
                return JsonResponse(INVALID_STATUS_RESPONSE, status=http_status.HTTP_400_BAD_REQUEST)

            setattr(
                obj,
                field_name,
                CheckStatus(
                    status=requested_status,
                    description=description,
                    user_date=DateUser(user=user)
                )
            )
            obj.save()

            return JsonResponse(
                {**SUCCESS_RESPONSE, action_type: requested_status},
                status=http_status.HTTP_200_OK
            )

        # Warehouse production timing
        elif action_type in ["production_start_date", "production_finished_date"]:
            setattr(obj, action_type, DateUser(user=user))
            obj.save()
            return JsonResponse(SUCCESS_RESPONSE, status=http_status.HTTP_200_OK)

        return JsonResponse({"error": "Unknown action"}, status=http_status.HTTP_400_BAD_REQUEST)

    except Exception:
        return JsonResponse(
            {"error": "An unexpected error occurred"},
            status=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
        )