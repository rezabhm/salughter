# api/v1/core/city/swagger.py
"""
Custom request serializers for City-specific actions.
Used for Swagger documentation and request validation.
"""

from rest_framework import serializers


class ChangeNameRequestSerializer(serializers.Serializer):
    """Serializer for validating change_name action."""
    name = serializers.CharField(max_length=50, help_text="New unique name for the city")


class ChangeCarCodeRequestSerializer(serializers.Serializer):
    """Serializer for validating change_car_code action."""
    car_code = serializers.IntegerField(min_value=0, help_text="New car code for the city")