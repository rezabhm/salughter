# api/v1/core/agriculture/utils.py
"""
Business logic and validation for Agriculture custom actions.
All validation, transactions, and error handling are centralized here.
"""

from django.db import transaction
from django.core.exceptions import ObjectDoesNotExist
from django.utils.translation import gettext_lazy as _

from apps.core.models.ownership import City
from .conf import http_ok, http_bad_request, http_not_found
from .swagger import ChangeNameRequestSerializer, ChangeCityRequestSerializer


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
    except Exception as e:
        return http_bad_request({"name": [str(e)]})

    return http_ok(message="Agriculture name changed successfully.")


def perform_change_city(instance, validated_data: dict):
    """
    Update the city foreign key association.
    """
    serializer = ChangeCityRequestSerializer(data=validated_data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)

    city_id = serializer.validated_data['city_id']
    try:
        city = City.objects.get(id=city_id)
        if instance.city_id == city_id:
            return http_ok(message="City is already assigned.")
        instance.city = city
        instance.save(update_fields=['city'])
    except ObjectDoesNotExist:
        return http_not_found(message="City not found.")

    return http_ok(message="City changed successfully.")