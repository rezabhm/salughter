# api/v1/accounts/contact/utils.py
"""Business logic and validation for contact actions."""

from django.db import transaction
from rest_framework import status
from rest_framework.response import Response
from apps.product.models import Unit
from apps.accounts.models import Contact
from .conf import http_bad_request, http_not_found, http_ok


def change_name(contact: Contact, data: dict) -> Response:
    serializer = NameUpdateSerializer(data=data)
    if not serializer.is_valid():
        return bad_request(serializer.errors)
    new_name = serializer.validated_data["name"]
    if new_name == contact.name:
        return ok(contact_serializer=ContactSerializer(contact))
    if Contact.objects.filter(name=new_name).exclude(pk=contact.pk).exists():
        return bad_request("A contact with this name already exists.")
    contact.name = new_name
    contact.save(update_fields=["name"])
    return ok(data=ContactSerializer(contact).data)


def add_units(contact: Contact, data: dict) -> Response:
    serializer = UnitIdsSerializer(data=data)
    if not serializer.is_valid():
        return bad_request(serializer.errors)
    unit_ids = serializer.validated_data["unit_ids"]
    units = Unit.objects.filter(id__in=unit_ids)
    if units.count() != len(unit_ids):
        return bad_request("Some unit IDs are invalid.")
    contact.units.add(*units)
    return ok(data=ContactSerializer(contact).data)


def remove_units(contact: Contact, data: dict) -> Response:
    serializer = UnitIdsSerializer(data=data)
    if not serializer.is_valid():
        return bad_request(serializer.errors)
    unit_ids = serializer.validated_data["unit_ids"]
    units = Unit.objects.filter(id__in=unit_ids)
    contact.units.remove(*units)
    return ok(data=ContactSerializer(contact).data)


def replace_units(contact: Contact, data: dict) -> Response:
    serializer = UnitIdsSerializer(data=data)
    if not serializer.is_valid():
        return bad_request(serializer.errors)
    unit_ids = serializer.validated_data["unit_ids"]
    units = Unit.objects.filter(id__in=unit_ids)
    if units.count() != len(unit_ids):
        return bad_request("Some unit IDs are invalid.")
    with transaction.atomic():
        contact.units.clear()
        contact.units.add(*units)
    return ok(data=ContactSerializer(contact).data)


def clear_units(contact: Contact, data: dict = None) -> Response:
    contact.units.clear()
    return ok(data=ContactSerializer(contact).data)


def add_unit(contact: Contact, data: dict) -> Response:
    serializer = SingleUnitSerializer(data=data)
    if not serializer.is_valid():
        return bad_request(serializer.errors)
    unit_id = serializer.validated_data["unit_id"]
    try:
        unit = Unit.objects.get(id=unit_id)
        contact.units.add(unit)
        return ok(data=ContactSerializer(contact).data)
    except Unit.DoesNotExist:
        return bad_request("Unit not found.")


def remove_unit(contact: Contact, data: dict) -> Response:
    serializer = SingleUnitSerializer(data=data)
    if not serializer.is_valid():
        return bad_request(serializer.errors)
    unit_id = serializer.validated_data["unit_id"]
    try:
        unit = Unit.objects.get(id=unit_id)
        contact.units.remove(unit)
        return ok(data=ContactSerializer(contact).data)
    except Unit.DoesNotExist:
        return bad_request("Unit not found.")