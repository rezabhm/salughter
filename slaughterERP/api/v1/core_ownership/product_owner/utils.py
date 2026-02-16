# api/v1/core/product_owner/utils.py
"""
Business logic and validation for ProductOwner custom actions.
All validation, transactions, and error handling are centralized here.
"""

from django.db import transaction
from django.core.exceptions import ObjectDoesNotExist

from apps.accounts.models import Contact
from .conf import http_ok, http_bad_request, http_not_found
from .swagger import ChangeContactRequestSerializer


def perform_change_contact(instance, validated_data: dict):
    """
    Update the contact foreign key and regenerate slug based on new contact name.
    """
    serializer = ChangeContactRequestSerializer(data=validated_data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)

    contact_id = serializer.validated_data['contact_id']
    try:
        new_contact = Contact.objects.get(id=contact_id)
        if instance.contact_id == contact_id:
            return http_ok(message="Contact is already assigned.")

        instance.contact = new_contact
        instance.slug = None  # Force slug regeneration in save()
        with transaction.atomic():
            instance.save(update_fields=['contact', 'slug'])
    except ObjectDoesNotExist:
        return http_not_found(message="Contact not found.")

    return http_ok(message="Contact changed successfully.")