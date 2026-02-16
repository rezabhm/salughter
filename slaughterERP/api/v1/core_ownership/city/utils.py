# api/v1/core/city/utils.py
"""
Business logic and validation for City custom actions.
All validation, transactions, and error handling are centralized here.
"""

from django.db import transaction
from django.core.exceptions import ValidationError as DjangoValidationError

from .conf import http_ok, http_bad_request
from .swagger import ChangeNameRequestSerializer, ChangeCarCodeRequestSerializer


def perform_change_name(instance, validated_data: dict):
    """
    Update only the name field and force slug regeneration.
    """
    serializer = ChangeNameRequestSerializer(data=validated_data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)

    new_name = serializer.validated_data['name'].strip()
    if new_name == instance.name:
        return http_ok(message="Name is already the same.")

    instance.name = new_name
    instance.slug = None  # Force regeneration in save()
    try:
        with transaction.atomic():
            instance.save(update_fields=['name', 'slug'])
    except DjangoValidationError as e:
        return http_bad_request({"name": [str(e)]})

    return http_ok(message="City name changed successfully.")


def perform_change_car_code(instance, validated_data: dict):
    """
    Update only the car_code field.
    """
    serializer = ChangeCarCodeRequestSerializer(data=validated_data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)

    new_car_code = serializer.validated_data['car_code']
    if new_car_code == instance.car_code:
        return http_ok(message="Car code is already the same.")

    instance.car_code = new_car_code
    try:
        with transaction.atomic():
            instance.save(update_fields=['car_code'])
    except DjangoValidationError as e:
        return http_bad_request({"car_code": [str(e)]})

    return http_ok(message="City car code changed successfully.")