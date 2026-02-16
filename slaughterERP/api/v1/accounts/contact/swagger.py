# api/v1/accounts/contact/swagger.py
"""
Custom request body schemas for detailed Swagger documentation.
"""

from rest_framework import serializers


class ChangeNameRequestSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=50, help_text="New unique name for the contact")


class UnitIdsRequestSerializer(serializers.Serializer):
    unit_ids = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=1,
        help_text="List of unit IDs"
    )


class SingleUnitRequestSerializer(serializers.Serializer):
    unit_id = serializers.IntegerField(help_text="Single unit ID")