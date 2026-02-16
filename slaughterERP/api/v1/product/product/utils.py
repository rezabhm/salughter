# api/v1/product/product/utils.py
"""
Business logic for Product custom actions.
"""

from django.db import transaction
from django.core.exceptions import ObjectDoesNotExist

from apps.product.models import ProductCategory, Unit
from .conf import http_ok, http_bad_request, http_not_found
from .swagger import (
    ChangeNameRequestSerializer, ChangeCodeRequestSerializer, ChangeCategoryRequestSerializer,
    AddUnitsRequestSerializer, RemoveUnitsRequestSerializer, ReplaceUnitsRequestSerializer,
    SingleUnitRequestSerializer,
)


def perform_change_name(instance, data: dict):
    serializer = ChangeNameRequestSerializer(data=data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)
    new_name = serializer.validated_data['name'].strip()
    if new_name == instance.name:
        return http_ok(message="Name unchanged.")
    instance.name = new_name
    instance.slug = None
    instance.save(update_fields=['name', 'slug'])
    return http_ok(message="Name updated.")


def perform_change_code(instance, data: dict):
    serializer = ChangeCodeRequestSerializer(data=data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)
    new_code = serializer.validated_data['code'].strip()
    if new_code == instance.code:
        return http_ok(message="Code unchanged.")
    if Product.objects.filter(code=new_code).exclude(pk=instance.pk).exists():
        return http_bad_request({"code": ["This code is already in use."]})
    instance.code = new_code
    instance.save(update_fields=['code'])
    return http_ok(message="Code updated.")


def perform_change_category(instance, data: dict):
    serializer = ChangeCategoryRequestSerializer(data=data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)
    try:
        new_category = ProductCategory.objects.get(id=serializer.validated_data['category_id'])
        if new_category == instance.category:
            return http_ok(message="Category unchanged.")
        instance.category = new_category
        instance.save(update_fields=['category'])
        return http_ok(message="Category updated.")
    except ObjectDoesNotExist:
        return http_not_found("Category not found.")


def perform_add_units(instance, data: dict):
    serializer = AddUnitsRequestSerializer(data=data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)
    unit_ids = serializer.validated_data['unit_ids']
    try:
        units = Unit.objects.filter(id__in=unit_ids)
        missing = set(unit_ids) - set(units.values_list('id', flat=True))
        if missing:
            return http_bad_request({"unit_ids": [f"Units with IDs {list(missing)} do not exist."]})
        instance.units.add(*units)
        return http_ok(message="Units added.")
    except Exception:
        return http_bad_request({"unit_ids": ["Invalid unit IDs."]})


def perform_remove_units(instance, data: dict):
    serializer = RemoveUnitsRequestSerializer(data=data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)
    unit_ids = serializer.validated_data['unit_ids']
    instance.units.remove(*unit_ids)
    return http_ok(message="Units removed.")


def perform_replace_units(instance, data: dict):
    serializer = ReplaceUnitsRequestSerializer(data=data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)
    unit_ids = serializer.validated_data['unit_ids']
    try:
        units = Unit.objects.filter(id__in=unit_ids)
        missing = set(unit_ids) - set(units.values_list('id', flat=True))
        if missing:
            return http_bad_request({"unit_ids": [f"Units with IDs {list(missing)} do not exist."]})
        with transaction.atomic():
            instance.units.clear()
            instance.units.add(*units)
        return http_ok(message="Units replaced.")
    except Exception:
        return http_bad_request({"unit_ids": ["Invalid unit IDs."]})


def perform_clear_units(instance, data=None):
    instance.units.clear()
    return http_ok(message="All units cleared.")


def perform_add_unit(instance, data: dict):
    serializer = SingleUnitRequestSerializer(data=data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)
    unit_id = serializer.validated_data['unit_id']
    try:
        unit = Unit.objects.get(id=unit_id)
        instance.units.add(unit)
        return http_ok(message="Unit added.")
    except ObjectDoesNotExist:
        return http_not_found("Unit not found.")


def perform_remove_unit(instance, data: dict):
    serializer = SingleUnitRequestSerializer(data=data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)
    unit_id = serializer.validated_data['unit_id']
    removed = instance.units.filter(id=unit_id).exists()
    instance.units.remove(unit_id)
    if not removed:
        return http_bad_request({"unit_id": ["Unit not associated."]})
    return http_ok(message="Unit removed.")