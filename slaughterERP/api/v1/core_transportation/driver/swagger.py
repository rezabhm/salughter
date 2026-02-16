# api/v1/core/driver/swagger.py
"""
Custom request serializers for Driver-specific actions.
Used for Swagger documentation and request validation.
"""

from rest_framework import serializers


class AddContactsRequestSerializer(serializers.Serializer):
    """Serializer for adding multiple contacts to a driver."""
    contact_ids = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=1,
        help_text="List of Contact primary keys to add"
    )


class RemoveContactsRequestSerializer(serializers.Serializer):
    """Serializer for removing multiple contacts from a driver."""
    contact_ids = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=1,
        help_text="List of Contact primary keys to remove"
    )


class ReplaceContactsRequestSerializer(serializers.Serializer):
    """Serializer for replacing all contacts of a driver."""
    contact_ids = serializers.ListField(
        child=serializers.IntegerField(),
        allow_empty=False,
        help_text="Complete list of Contact primary keys to set"
    )


class SingleContactRequestSerializer(serializers.Serializer):
    """Serializer for actions involving a single contact (add_contact / remove_contact)."""
    contact_id = serializers.IntegerField(help_text="Primary key of the Contact")