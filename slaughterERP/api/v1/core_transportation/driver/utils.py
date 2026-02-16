# api/v1/core/driver/utils.py
"""
Business logic and validation for Driver custom actions.
All validation, transactions, and error handling are centralized here.
"""

from django.db import transaction
from django.core.exceptions import ObjectDoesNotExist

from apps.accounts.models import Contact
from .conf import http_ok, http_bad_request, http_not_found
from .swagger import (
    AddContactsRequestSerializer,
    RemoveContactsRequestSerializer,
    ReplaceContactsRequestSerializer,
    SingleContactRequestSerializer,
)


def perform_add_contacts(instance, validated_data: dict):
    """Add multiple contacts to the driver."""
    serializer = AddContactsRequestSerializer(data=validated_data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)

    contact_ids = serializer.validated_data['contact_ids']
    try:
        contacts = Contact.objects.filter(id__in=contact_ids)
        missing = set(contact_ids) - set(contacts.values_list('id', flat=True))
        if missing:
            return http_bad_request({"contact_ids": [f"Contacts with IDs {list(missing)} do not exist."]})
        instance.contacts.add(*contacts)
    except Exception:
        return http_bad_request({"contact_ids": ["Invalid contact IDs provided."]})

    return http_ok(message="Contacts added successfully.")


def perform_remove_contacts(instance, validated_data: dict):
    """Remove multiple contacts from the driver."""
    serializer = RemoveContactsRequestSerializer(data=validated_data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)

    contact_ids = serializer.validated_data['contact_ids']
    removed_count = instance.contacts.filter(id__in=contact_ids).count()
    instance.contacts.remove(*contact_ids)
    if removed_count == 0:
        return http_bad_request({"contact_ids": ["None of the provided contacts were associated with this driver."]})

    return http_ok(message="Contacts removed successfully.")


def perform_replace_contacts(instance, validated_data: dict):
    """Replace all current contacts with a new set."""
    serializer = ReplaceContactsRequestSerializer(data=validated_data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)

    contact_ids = serializer.validated_data['contact_ids']
    try:
        contacts = Contact.objects.filter(id__in=contact_ids)
        missing = set(contact_ids) - set(contacts.values_list('id', flat=True))
        if missing:
            return http_bad_request({"contact_ids": [f"Contacts with IDs {list(missing)} do not exist."]})
        with transaction.atomic():
            instance.contacts.clear()
            instance.contacts.add(*contacts)
    except Exception:
        return http_bad_request({"contact_ids": ["Invalid contact IDs provided."]})

    return http_ok(message="Contacts replaced successfully.")


def perform_clear_contacts(instance, validated_data: dict = None):
    """Remove all contacts from the driver."""
    instance.contacts.clear()
    return http_ok(message="All contacts cleared successfully.")


def perform_add_contact(instance, validated_data: dict):
    """Add a single contact."""
    serializer = SingleContactRequestSerializer(data=validated_data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)

    contact_id = serializer.validated_data['contact_id']
    try:
        contact = Contact.objects.get(id=contact_id)
        instance.contacts.add(contact)
    except ObjectDoesNotExist:
        return http_not_found(message="Contact not found.")

    return http_ok(message="Contact added successfully.")


def perform_remove_contact(instance, validated_data: dict):
    """Remove a single contact."""
    serializer = SingleContactRequestSerializer(data=validated_data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)

    contact_id = serializer.validated_data['contact_id']
    removed = instance.contacts.filter(id=contact_id).exists()
    instance.contacts.remove(contact_id)
    if not removed:
        return http_bad_request({"contact_id": ["Contact not associated with this driver."]})

    return http_ok(message="Contact removed successfully.")