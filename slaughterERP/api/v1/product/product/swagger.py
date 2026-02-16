# api/v1/product/product/swagger.py
"""
Custom request serializers for Product-specific actions.
"""

from rest_framework import serializers


class ChangeNameRequestSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100, help_text="New name for the product")


class ChangeCodeRequestSerializer(serializers.Serializer):
    code = serializers.CharField(max_length=120, help_text="New unique code for the product")


class ChangeCategoryRequestSerializer(serializers.Serializer):
    category_id = serializers.IntegerField(help_text="Primary key of the new ProductCategory")


class AddUnitsRequestSerializer(serializers.Serializer):
    unit_ids = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=1,
        help_text="List of Unit primary keys to add"
    )


class RemoveUnitsRequestSerializer(serializers.Serializer):
    unit_ids = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=1,
        help_text="List of Unit primary keys to remove"
    )


class ReplaceUnitsRequestSerializer(serializers.Serializer):
    unit_ids = serializers.ListField(
        child=serializers.IntegerField(),
        allow_empty=False,
        help_text="Complete list of Unit primary keys to set"
    )


class SingleUnitRequestSerializer(serializers.Serializer):
    unit_id = serializers.IntegerField(help_text="Primary key of the Unit")