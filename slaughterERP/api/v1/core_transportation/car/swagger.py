# api/v1/core/car/swagger.py
"""
Custom request serializers for all Car actions.
"""

from rest_framework import serializers


class ChangePrefixNumberRequestSerializer(serializers.Serializer):
    prefix_number = serializers.IntegerField(min_value=0)


class ChangeAlphabetRequestSerializer(serializers.Serializer):
    alphabet = serializers.CharField(max_length=2, min_length=1)


class ChangePostfixNumberRequestSerializer(serializers.Serializer):
    postfix_number = serializers.IntegerField(min_value=0)


class ChangeCityRequestSerializer(serializers.Serializer):
    city_id = serializers.IntegerField()


class SetHasRefrigeratorRequestSerializer(serializers.Serializer):
    has_refrigerator = serializers.BooleanField()


class ChangeProductCategoryRequestSerializer(serializers.Serializer):
    product_category_id = serializers.IntegerField()


class SetRepetitiveRequestSerializer(serializers.Serializer):
    repetitive = serializers.BooleanField()


class ChangeDriverRequestSerializer(serializers.Serializer):
    driver_id = serializers.IntegerField(allow_null=True, required=False)


class ChangePlateRequestSerializer(serializers.Serializer):
    prefix_number = serializers.IntegerField(min_value=0)
    alphabet = serializers.CharField(max_length=2, min_length=1)
    postfix_number = serializers.IntegerField(min_value=0)
    city_id = serializers.IntegerField(required=False)


class ChangeAllBasicRequestSerializer(serializers.Serializer):
    prefix_number = serializers.IntegerField(min_value=0, required=False)
    alphabet = serializers.CharField(max_length=2, min_length=1, required=False)
    postfix_number = serializers.IntegerField(min_value=0, required=False)
    city_id = serializers.IntegerField(required=False)
    has_refrigerator = serializers.BooleanField(required=False)
    repetitive = serializers.BooleanField(required=False)
    product_category_id = serializers.IntegerField(required=False)
    driver_id = serializers.IntegerField(allow_null=True, required=False)