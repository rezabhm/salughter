# api/v1/product/unit/swagger.py
"""
Custom request serializers for Unit-specific actions.
"""

from rest_framework import serializers


class ChangeNameRequestSerializer(serializers.Serializer):
    """Serializer for validating change_name action."""
    name = serializers.CharField(max_length=50, help_text="New unique name for the unit")