# api/v1/core/car/swagger_decorator.py
"""
Complete Swagger decorators for all actions - both Admin and User.
"""

from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from django.utils.decorators import method_decorator

from apps.core.serializers import CarSerializer
from .swagger import (
    ChangePrefixNumberRequestSerializer, ChangeAlphabetRequestSerializer,
    ChangePostfixNumberRequestSerializer, ChangeCityRequestSerializer,
    SetHasRefrigeratorRequestSerializer, ChangeProductCategoryRequestSerializer,
    SetRepetitiveRequestSerializer, ChangeDriverRequestSerializer,
    ChangePlateRequestSerializer, ChangeAllBasicRequestSerializer,
)


# ───────────────────────────── Admin Decorators ──────────────────────────────

def admin_list_decorator():
    return swagger_auto_schema(
        operation_summary="List all cars",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.transportation.car'],
        responses={200: CarSerializer(many=True)}
    )


def admin_retrieve_decorator():
    return swagger_auto_schema(
        operation_summary="Retrieve a car",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.transportation.car'],
        responses={200: CarSerializer, 404: 'Not Found'}
    )


def admin_create_decorator():
    return swagger_auto_schema(
        operation_summary="Create a new car",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.transportation.car'],
        request_body=CarSerializer,
        responses={201: CarSerializer}
    )


def admin_update_decorator():
    return swagger_auto_schema(
        operation_summary="Fully update a car",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.transportation.car'],
        request_body=CarSerializer,
        responses={200: CarSerializer}
    )


def admin_partial_update_decorator():
    return swagger_auto_schema(
        operation_summary="Partially update a car",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.transportation.car'],
        request_body=CarSerializer,
        responses={200: CarSerializer}
    )


def admin_destroy_decorator():
    return swagger_auto_schema(
        operation_summary="Delete a car",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.transportation.car'],
        responses={204: 'No Content'}
    )


def admin_change_prefix_number_decorator():
    return swagger_auto_schema(
        operation_summary="Change prefix number",
        tags=['admin.core.transportation.car'],
        request_body=ChangePrefixNumberRequestSerializer,
        responses={200: CarSerializer}
    )


def admin_change_alphabet_decorator():
    return swagger_auto_schema(
        operation_summary="Change alphabet",
        tags=['admin.core.transportation.car'],
        request_body=ChangeAlphabetRequestSerializer,
        responses={200: CarSerializer}
    )


def admin_change_postfix_number_decorator():
    return swagger_auto_schema(
        operation_summary="Change postfix number",
        tags=['admin.core.transportation.car'],
        request_body=ChangePostfixNumberRequestSerializer,
        responses={200: CarSerializer}
    )


def admin_change_city_decorator():
    return swagger_auto_schema(
        operation_summary="Change city",
        tags=['admin.core.transportation.car'],
        request_body=ChangeCityRequestSerializer,
        responses={200: CarSerializer}
    )


def admin_toggle_has_refrigerator_decorator():
    return swagger_auto_schema(
        operation_summary="Toggle refrigerator",
        tags=['admin.core.transportation.car'],
        responses={200: CarSerializer}
    )


def admin_set_has_refrigerator_decorator():
    return swagger_auto_schema(
        operation_summary="Set refrigerator",
        tags=['admin.core.transportation.car'],
        request_body=SetHasRefrigeratorRequestSerializer,
        responses={200: CarSerializer}
    )


def admin_change_product_category_decorator():
    return swagger_auto_schema(
        operation_summary="Change product category",
        tags=['admin.core.transportation.car'],
        request_body=ChangeProductCategoryRequestSerializer,
        responses={200: CarSerializer}
    )


def admin_toggle_repetitive_decorator():
    return swagger_auto_schema(
        operation_summary="Toggle repetitive",
        tags=['admin.core.transportation.car'],
        responses={200: CarSerializer}
    )


def admin_set_repetitive_decorator():
    return swagger_auto_schema(
        operation_summary="Set repetitive",
        tags=['admin.core.transportation.car'],
        request_body=SetRepetitiveRequestSerializer,
        responses={200: CarSerializer}
    )


def admin_change_driver_decorator():
    return swagger_auto_schema(
        operation_summary="Change driver",
        tags=['admin.core.transportation.car'],
        request_body=ChangeDriverRequestSerializer,
        responses={200: CarSerializer}
    )


def admin_remove_driver_decorator():
    return swagger_auto_schema(
        operation_summary="Remove driver",
        tags=['admin.core.transportation.car'],
        responses={200: CarSerializer}
    )


def admin_change_plate_decorator():
    return swagger_auto_schema(
        operation_summary="Change complete plate (all parts)",
        tags=['admin.core.transportation.car'],
        request_body=ChangePlateRequestSerializer,
        responses={200: CarSerializer}
    )


def admin_change_all_basic_decorator():
    return swagger_auto_schema(
        operation_summary="Bulk update all changeable fields",
        tags=['admin.core.transportation.car'],
        request_body=ChangeAllBasicRequestSerializer,
        responses={200: CarSerializer}
    )


# ───────────────────────────── User Decorators ───────────────────────────────

def user_list_decorator():
    return swagger_auto_schema(
        operation_summary="List all cars",
        operation_description="Accessible to authenticated users.",
        tags=['core.transportation.car'],
        responses={200: CarSerializer(many=True)}
    )


def user_retrieve_decorator():
    return swagger_auto_schema(
        operation_summary="Retrieve a car",
        operation_description="Accessible to authenticated users.",
        tags=['core.transportation.car'],
        responses={200: CarSerializer}
    )


def user_create_decorator():
    return swagger_auto_schema(
        operation_summary="Create a new car",
        operation_description="Accessible to authenticated users.",
        tags=['core.transportation.car'],
        request_body=CarSerializer,
        responses={201: CarSerializer}
    )


def user_change_prefix_number_decorator():
    return swagger_auto_schema(
        operation_summary="Change prefix number",
        tags=['core.transportation.car'],
        request_body=ChangePrefixNumberRequestSerializer,
        responses={200: CarSerializer}
    )


def user_change_alphabet_decorator():
    return swagger_auto_schema(
        operation_summary="Change alphabet",
        tags=['core.transportation.car'],
        request_body=ChangeAlphabetRequestSerializer,
        responses={200: CarSerializer}
    )


def user_change_postfix_number_decorator():
    return swagger_auto_schema(
        operation_summary="Change postfix number",
        tags=['core.transportation.car'],
        request_body=ChangePostfixNumberRequestSerializer,
        responses={200: CarSerializer}
    )


def user_change_city_decorator():
    return swagger_auto_schema(
        operation_summary="Change city",
        tags=['core.transportation.car'],
        request_body=ChangeCityRequestSerializer,
        responses={200: CarSerializer}
    )


def user_toggle_has_refrigerator_decorator():
    return swagger_auto_schema(
        operation_summary="Toggle refrigerator",
        tags=['core.transportation.car'],
        responses={200: CarSerializer}
    )


def user_set_has_refrigerator_decorator():
    return swagger_auto_schema(
        operation_summary="Set refrigerator",
        tags=['core.transportation.car'],
        request_body=SetHasRefrigeratorRequestSerializer,
        responses={200: CarSerializer}
    )


def user_change_product_category_decorator():
    return swagger_auto_schema(
        operation_summary="Change product category",
        tags=['core.transportation.car'],
        request_body=ChangeProductCategoryRequestSerializer,
        responses={200: CarSerializer}
    )


def user_toggle_repetitive_decorator():
    return swagger_auto_schema(
        operation_summary="Toggle repetitive",
        tags=['core.transportation.car'],
        responses={200: CarSerializer}
    )


def user_set_repetitive_decorator():
    return swagger_auto_schema(
        operation_summary="Set repetitive",
        tags=['core.transportation.car'],
        request_body=SetRepetitiveRequestSerializer,
        responses={200: CarSerializer}
    )


def user_change_driver_decorator():
    return swagger_auto_schema(
        operation_summary="Change driver",
        tags=['core.transportation.car'],
        request_body=ChangeDriverRequestSerializer,
        responses={200: CarSerializer}
    )


def user_remove_driver_decorator():
    return swagger_auto_schema(
        operation_summary="Remove driver",
        tags=['core.transportation.car'],
        responses={200: CarSerializer}
    )


def user_change_plate_decorator():
    return swagger_auto_schema(
        operation_summary="Change complete plate",
        tags=['core.transportation.car'],
        request_body=ChangePlateRequestSerializer,
        responses={200: CarSerializer}
    )


def user_change_all_basic_decorator():
    return swagger_auto_schema(
        operation_summary="Bulk update all fields",
        tags=['core.transportation.car'],
        request_body=ChangeAllBasicRequestSerializer,
        responses={200: CarSerializer}
    )