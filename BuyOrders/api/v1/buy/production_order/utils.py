# api/v1/buy/production_order/utils.py

"""
Utility functions for handling ProductionOrder actions.

Centralizes business logic for workflow transitions and field modifications,
including status validation, object updates, and response generation.
"""

from django.http import JsonResponse
from rest_framework import status as http_status

from apps.buy.documents import ProductionOrder
from apps.core.documents import CheckStatus, DateUser, Price
from utils.models_utils import get_model_object

from .constant import PRODUCTION_ORDER_STATUS as STATUS, ACTION_ALLOWED_STATUS


# Standard response templates
SUCCESS_RESPONSE = {"message": "Operation completed successfully"}
NOT_FOUND_RESPONSE = {"message": "Production order not found"}
INVALID_STATE_RESPONSE = {"error": "Invalid operation for current order status"}
INVALID_DATA_RESPONSE = {"error": "Invalid input data"}


def _validate_action_status(current_status: str, action_type: str) -> bool:
    """
    Validate whether the requested action is allowed in the current order status.

    Args:
        current_status (str): Current status of the ProductionOrder.
        action_type (str): The action being attempted.

    Returns:
        bool: True if the action is permitted, False otherwise.
    """
    allowed_statuses = ACTION_ALLOWED_STATUS.get(action_type, [])
    return current_status in allowed_statuses


def _handle_workflow_status_action(obj, action_type: str, validated_data: dict, user: str):
    """
    Handle workflow status transition actions (verified, received, finished, done, cancelled).

    Creates a CheckStatus record, updates the corresponding field, and transitions
    the main `status` field according to business rules.

    Args:
        obj: The ProductionOrder instance.
        action_type (str): One of 'verified', 'received', 'finished', 'done', 'cancelled'.
        validated_data (dict): Validated payload from the request.
        user (str): Username performing the action.
    """
    action_status = validated_data.get('status', False)
    description = validated_data.get('description', '')

    check_status = CheckStatus(
        status=action_status,
        description=description,
        user_date=DateUser(user=user)
    )
    setattr(obj, action_type, check_status)

    # Define next status based on action and outcome
    status_map = {
        'verified': STATUS["PENDING_RECEIVED"] if action_status else STATUS["UNVERIFIED"],
        'received': STATUS["PENDING_FINISHED"] if action_status else STATUS["UNRECEIVED"],
        'finished': "done" if action_status else STATUS["UNFINISHED"],
        'done': "done",
        'cancelled': STATUS["CANCELLED"],
    }
    obj.status = status_map[action_type]

    # Special handling for 'done' action: update weight, quality, and price
    if action_type == 'done' and action_status:
        obj.weight = validated_data.get('weight')
        obj.quality = validated_data.get('quality')
        price_data = validated_data.get('price')
        if price_data:
            obj.price = Price(**price_data)


def _handle_change_actions(obj, action_type: str, validated_data: dict):
    """
    Handle field modification actions (change_car, change_order_information, etc.).

    Updates specific fields on the ProductionOrder instance based on the action type.

    Args:
        obj: The ProductionOrder instance.
        action_type (str): Action name starting with 'change_'.
        validated_data (dict): Validated payload containing new values.
    """
    change_map = {
        'change_car': ('car', lambda o, v: setattr(o, 'car', v)),
        'change_order_information': ('order_information', lambda o, v: setattr(o, 'order_information', v)),
        'change_required': (None, lambda o, d: (
            setattr(o, 'required_weight', d.get('required_weight', o.required_weight)) or
            setattr(o, 'required_number', d.get('required_number', o.required_number))
        )),
        'change_weight': ('weight', lambda o, v: setattr(o, 'weight', v)),
        'change_quality': ('quality', lambda o, v: setattr(o, 'quality', v)),
        'change_price': (None, lambda o, d: setattr(o, 'price', Price(**d.get('price', {}))) if d.get('price') else None),
    }

    _, updater = change_map[action_type]
    updater(obj, validated_data)


def action_handler(
    user: str,
    slug_id: str,
    lookup_field: str,
    action_type: str,
    validated_data: dict,
    model=ProductionOrder
):
    """
    Central handler for all custom actions on ProductionOrder.

    Performs object retrieval, status validation, action execution,
    persistence, and response generation.

    Args:
        user (str): Username of the requesting user.
        slug_id (str): Identifier of the ProductionOrder (usually 'id').
        lookup_field (str): Field to use for lookup (default: 'id').
        action_type (str): Type of action to perform.
        validated_data (dict): Validated and cleaned request data.
        model: Mongoengine Document class (defaults to ProductionOrder).

    Returns:
        JsonResponse: HTTP response with success/error details.
    """
    obj = get_model_object(model, {lookup_field: slug_id})
    if not obj:
        return JsonResponse(NOT_FOUND_RESPONSE, status=http_status.HTTP_404_NOT_FOUND)

    try:
        if not _validate_action_status(obj.status, action_type):
            return JsonResponse(
                INVALID_STATE_RESPONSE,
                status=http_status.HTTP_400_BAD_REQUEST
            )

        if action_type in ['verified', 'received', 'finished', 'done', 'cancelled']:
            _handle_workflow_status_action(obj, action_type, validated_data, user)
        elif action_type.startswith('change_'):
            _handle_change_actions(obj, action_type, validated_data)
        else:
            raise ValueError("Unknown action type")

        obj.save()

        return JsonResponse(
            {**SUCCESS_RESPONSE, "new_status": obj.status},
            status=http_status.HTTP_200_OK
        )

    except ValueError as e:
        return JsonResponse(
            {"error": str(e)},
            status=http_status.HTTP_400_BAD_REQUEST
        )
    except Exception as e:
        return JsonResponse(
            {"error": "An unexpected error occurred"},
            status=http_status.HTTP_500_INTERNAL_SERVER_ERROR
        )