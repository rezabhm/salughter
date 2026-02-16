# api/v1/product/unit/utils.py
"""
Business logic and validation for Unit custom actions.
"""

from django.db import transaction
from django.core.exceptions import ValidationError as DjangoValidationError

from .conf import http_ok, http_bad_request
from .swagger import ChangeNameRequestSerializer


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

    return http_ok(message="Unit name changed successfully.")