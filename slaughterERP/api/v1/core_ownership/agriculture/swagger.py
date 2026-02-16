# api/v1/core/agriculture/swagger.py
"""
Custom request serializers for Agriculture-specific actions.
Used for Swagger documentation and request validation.
"""

from rest_framework import serializers


class ChangeNameRequestSerializer(serializers.Serializer):
    """Serializer for validating change_name action."""
    name = serializers.CharField(max_length=50, help_text="New name for the agriculture entity")


class ChangeCityRequestSerializer(serializers.Serializer):
    """Serializer for validating change_city action."""
    city_id = serializers.IntegerField(help_text="Primary key of the new City")