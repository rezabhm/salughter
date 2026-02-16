# api/v1/core/car/utils.py
"""
Complete business logic for all Car custom actions.
"""

from django.db import transaction
from django.core.exceptions import ObjectDoesNotExist, ValidationError as DjangoValidationError

from apps.core.models.ownership import City
from apps.core.models.transportation import Driver
from apps.product.models import ProductCategory
from .conf import http_ok, http_bad_request, http_not_found
from .swagger import (
    ChangePrefixNumberRequestSerializer, ChangeAlphabetRequestSerializer,
    ChangePostfixNumberRequestSerializer, ChangeCityRequestSerializer,
    SetHasRefrigeratorRequestSerializer, ChangeProductCategoryRequestSerializer,
    SetRepetitiveRequestSerializer, ChangeDriverRequestSerializer,
    ChangePlateRequestSerializer, ChangeAllBasicRequestSerializer,
)


def perform_change_prefix_number(instance, data):
    serializer = ChangePrefixNumberRequestSerializer(data=data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)
    new_value = serializer.validated_data['prefix_number']
    if new_value == instance.prefix_number:
        return http_ok(message="Prefix number unchanged.")
    instance.prefix_number = new_value
    instance.slug = None  # force regeneration
    instance.save(update_fields=['prefix_number', 'slug'])
    return http_ok(message="Prefix number updated.")


def perform_change_alphabet(instance, data):
    serializer = ChangeAlphabetRequestSerializer(data=data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)
    new_value = serializer.validated_data['alphabet'].upper()
    if new_value == instance.alphabet:
        return http_ok(message="Alphabet unchanged.")
    instance.alphabet = new_value
    instance.slug = None
    instance.save(update_fields=['alphabet', 'slug'])
    return http_ok(message="Alphabet updated.")


def perform_change_postfix_number(instance, data):
    serializer = ChangePostfixNumberRequestSerializer(data=data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)
    new_value = serializer.validated_data['postfix_number']
    if new_value == instance.postfix_number:
        return http_ok(message="Postfix number unchanged.")
    instance.postfix_number = new_value
    instance.slug = None
    instance.save(update_fields=['postfix_number', 'slug'])
    return http_ok(message="Postfix number updated.")


def perform_change_city(instance, data):
    serializer = ChangeCityRequestSerializer(data=data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)
    try:
        new_city = City.objects.get(id=serializer.validated_data['city_id'])
        if new_city == instance.city_code:
            return http_ok(message="City unchanged.")
        instance.city_code = new_city
        instance.slug = None
        instance.save(update_fields=['city_code', 'slug'])
        return http_ok(message="City updated.")
    except ObjectDoesNotExist:
        return http_not_found("City not found.")


def perform_toggle_has_refrigerator(instance, data=None):
    instance.has_refrigerator = not instance.has_refrigerator
    instance.save(update_fields=['has_refrigerator'])
    status = "has refrigerator" if instance.has_refrigerator else "no refrigerator"
    return http_ok(message=f"Car now {status}.")


def perform_set_has_refrigerator(instance, data):
    serializer = SetHasRefrigeratorRequestSerializer(data=data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)
    if instance.has_refrigerator == serializer.validated_data['has_refrigerator']:
        return http_ok(message="No change needed.")
    instance.has_refrigerator = serializer.validated_data['has_refrigerator']
    instance.save(update_fields=['has_refrigerator'])
    return http_ok(message="Refrigerator status updated.")


def perform_change_product_category(instance, data):
    serializer = ChangeProductCategoryRequestSerializer(data=data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)
    try:
        new_cat = ProductCategory.objects.get(id=serializer.validated_data['product_category_id'])
        if new_cat == instance.product_category:
            return http_ok(message="Product category unchanged.")
        instance.product_category = new_cat
        instance.save(update_fields=['product_category'])
        return http_ok(message="Product category updated.")
    except ObjectDoesNotExist:
        return http_not_found("Product category not found.")


def perform_toggle_repetitive(instance, data=None):
    instance.repetitive = not instance.repetitive
    instance.save(update_fields=['repetitive'])
    status = "repetitive" if instance.repetitive else "non-repetitive"
    return http_ok(message=f"Car now {status}.")


def perform_set_repetitive(instance, data):
    serializer = SetRepetitiveRequestSerializer(data=data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)
    if instance.repetitive == serializer.validated_data['repetitive']:
        return http_ok(message="No change needed.")
    instance.repetitive = serializer.validated_data['repetitive']
    instance.save(update_fields=['repetitive'])
    return http_ok(message="Repetitive status updated.")


def perform_change_driver(instance, data):
    serializer = ChangeDriverRequestSerializer(data=data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)
    driver_id = serializer.validated_data.get('driver_id')
    if driver_id is None:
        instance.driver = None
        instance.save(update_fields=['driver'])
        return http_ok(message="Driver removed.")
    try:
        instance.driver = Driver.objects.get(id=driver_id)
        instance.save(update_fields=['driver'])
        return http_ok(message="Driver changed.")
    except ObjectDoesNotExist:
        return http_not_found("Driver not found.")


def perform_remove_driver(instance, data=None):
    if not instance.driver:
        return http_ok(message="No driver to remove.")
    instance.driver = None
    instance.save(update_fields=['driver'])
    return http_ok(message="Driver removed.")


def perform_change_plate(instance, data):
    serializer = ChangePlateRequestSerializer(data=data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)
    validated = serializer.validated_data
    update_fields = []
    if 'prefix_number' in validated:
        instance.prefix_number = validated['prefix_number']
        update_fields.append('prefix_number')
    if 'alphabet' in validated:
        instance.alphabet = validated['alphabet'].upper()
        update_fields.append('alphabet')
    if 'postfix_number' in validated:
        instance.postfix_number = validated['postfix_number']
        update_fields.append('postfix_number')
    if 'city_id' in validated:
        try:
            instance.city_code = City.objects.get(id=validated['city_id'])
            update_fields.append('city_code')
        except ObjectDoesNotExist:
            return http_not_found("City not found.")
    if update_fields:
        instance.slug = None
        instance.save(update_fields=update_fields + ['slug'])
        return http_ok(message="Plate updated.")
    return http_ok(message="No changes provided.")


def perform_change_all_basic(instance, data):
    serializer = ChangeAllBasicRequestSerializer(data=data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)
    validated = serializer.validated_data
    update_fields = []
    changed = False

    for field in ['prefix_number', 'alphabet', 'postfix_number', 'has_refrigerator', 'repetitive']:
        if field in validated:
            setattr(instance, field, validated[field])
            update_fields.append(field)
            changed = True

    if 'city_id' in validated:
        try:
            instance.city_code = City.objects.get(id=validated['city_id'])
            update_fields.append('city_code')
            changed = True
        except ObjectDoesNotExist:
            return http_not_found("City not found.")

    if 'product_category_id' in validated:
        try:
            instance.product_category = ProductCategory.objects.get(id=validated['product_category_id'])
            update_fields.append('product_category')
            changed = True
        except ObjectDoesNotExist:
            return http_not_found("Product category not found.")

    if 'driver_id' in validated:
        driver_id = validated['driver_id']
        if driver_id is None:
            instance.driver = None
            update_fields.append('driver')
            changed = True
        else:
            try:
                instance.driver = Driver.objects.get(id=driver_id)
                update_fields.append('driver')
                changed = True
            except ObjectDoesNotExist:
                return http_not_found("Driver not found.")

    if changed:
        if any(f in update_fields for f in ['prefix_number', 'alphabet', 'postfix_number', 'city_code']):
            instance.slug = None
            update_fields.append('slug')
        instance.save(update_fields=update_fields)
        return http_ok(message="Basic information updated.")
    return http_ok(message="No changes provided.")