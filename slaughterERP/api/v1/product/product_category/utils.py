# api/v1/product/product_category/utils.py
"""
Business logic for ProductCategory actions.
"""

from django.db import transaction
from django.db.models import ProtectedError
from django.core.exceptions import ValidationError as DjangoValidationError

from .conf import http_ok, http_bad_request, http_conflict
from .swagger import ChangeNameRequestSerializer


def perform_change_name(instance, validated_data: dict):
    """
    Update name and regenerate slug.
    """
    serializer = ChangeNameRequestSerializer(data=validated_data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)

    new_name = serializer.validated_data['name'].strip()
    if new_name == instance.name:
        return http_ok(message="Name is already the same.")

    instance.name = new_name
    instance.slug = None  # Force regeneration
    try:
        with transaction.atomic():
            instance.save(update_fields=['name', 'slug'])
    except DjangoValidationError as e:
        return http_bad_request({"name": [str(e)]})

    return http_ok(message="Product category name changed successfully.")


def perform_safe_destroy(instance):
    """
    Safely destroy instance and handle ProtectedError.
    """
    try:
        instance.delete()
        return http_no_content(message="Product category deleted successfully.")
    except ProtectedError:
        return http_conflict(
            message="Cannot delete this category because it is assigned to one or more products or cars."
        )