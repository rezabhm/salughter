# api/v1/product/product_category/swagger.py
"""
Custom request serializers for ProductCategory actions.
"""

from rest_framework import serializers


class ChangeNameRequestSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=50, help_text="New unique name for the product category")