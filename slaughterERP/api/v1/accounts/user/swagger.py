# api/v1/accounts/user/swagger.py
"""
Custom request serializers for User-specific actions.
Used for Swagger documentation and request validation in custom actions.
"""

from rest_framework import serializers


class AddRolesRequestSerializer(serializers.Serializer):
    """Serializer for adding multiple roles to a user."""
    role_ids = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=1,
        help_text="List of Role primary keys to add"
    )


class RemoveRolesRequestSerializer(serializers.Serializer):
    """Serializer for removing multiple roles from a user."""
    role_ids = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=1,
        help_text="List of Role primary keys to remove"
    )


class ReplaceRolesRequestSerializer(serializers.Serializer):
    """Serializer for replacing all roles of a user."""
    role_ids = serializers.ListField(
        child=serializers.IntegerField(),
        allow_empty=False,
        help_text="Complete list of Role primary keys to set"
    )


class SingleRoleRequestSerializer(serializers.Serializer):
    """Serializer for actions involving a single role (add_role / remove_role)."""
    role_id = serializers.IntegerField(help_text="Primary key of the Role")