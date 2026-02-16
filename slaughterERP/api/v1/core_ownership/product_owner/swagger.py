# api/v1/core/product_owner/swagger.py
"""
Custom request serializers for ProductOwner-specific actions.
Used for Swagger documentation and request validation.
"""

from rest_framework import serializers


class ChangeContactRequestSerializer(serializers.Serializer):
    """Serializer for validating change_contact action."""
    contact_id = serializers.IntegerField(help_text="Primary key of the new Contact")