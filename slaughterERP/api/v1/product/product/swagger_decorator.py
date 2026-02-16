# api/v1/product/product/swagger_decorator.py
"""
All @swagger_auto_schema decorators for Product endpoints.
"""

from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from django.utils.decorators import method_decorator

from apps.product.serializers import ProductSerializer
from .swagger import (
    ChangeNameRequestSerializer, ChangeCodeRequestSerializer, ChangeCategoryRequestSerializer,
    AddUnitsRequestSerializer, RemoveUnitsRequestSerializer, ReplaceUnitsRequestSerializer,
    SingleUnitRequestSerializer,
)


# --------------------------- Admin Decorators ---------------------------

def admin_list_decorator():
    return swagger_auto_schema(
        operation_summary="List all products",
        operation_description="Only accessible to admin users.",
        tags=['admin.product.product'],
        manual_parameters=[
            openapi.Parameter('search', openapi.IN_QUERY, description="Search by name, code, category, units", type=openapi.TYPE_STRING),
            openapi.Parameter('name', openapi.IN_QUERY, type=openapi.TYPE_STRING),
            openapi.Parameter('code', openapi.IN_QUERY, type=openapi.TYPE_STRING),
            openapi.Parameter('category', openapi.IN_QUERY, type=openapi.TYPE_INTEGER),
            openapi.Parameter('unit', openapi.IN_QUERY, type=openapi.TYPE_INTEGER),
        ],
        responses={200: ProductSerializer(many=True)}
    )


def admin_retrieve_decorator():
    return swagger_auto_schema(
        operation_summary="Retrieve a product",
        operation_description="Only accessible to admin users.",
        tags=['admin.product.product'],
        responses={200: ProductSerializer}
    )


def admin_create_decorator():
    return swagger_auto_schema(
        operation_summary="Create a new product",
        operation_description="Only accessible to admin users.",
        tags=['admin.product.product'],
        request_body=ProductSerializer,
        responses={201: ProductSerializer}
    )


def admin_update_decorator():
    return swagger_auto_schema(
        operation_summary="Fully update a product",
        operation_description="Only accessible to admin users.",
        tags=['admin.product.product'],
        request_body=ProductSerializer,
        responses={200: ProductSerializer}
    )


def admin_partial_update_decorator():
    return swagger_auto_schema(
        operation_summary="Partially update a product",
        operation_description="Only accessible to admin users.",
        tags=['admin.product.product'],
        request_body=ProductSerializer,
        responses={200: ProductSerializer}
    )


def admin_destroy_decorator():
    return swagger_auto_schema(
        operation_summary="Delete a product",
        operation_description="Only accessible to admin users.",
        tags=['admin.product.product'],
        responses={204: 'No Content'}
    )


def admin_change_name_decorator():
    return swagger_auto_schema(
        operation_summary="Change product name",
        operation_description="Only accessible to admin users. Regenerates slug.",
        tags=['admin.product.product'],
        request_body=ChangeNameRequestSerializer,
        responses={200: ProductSerializer}
    )


def admin_change_code_decorator():
    return swagger_auto_schema(
        operation_summary="Change product code",
        operation_description="Only accessible to admin users.",
        tags=['admin.product.product'],
        request_body=ChangeCodeRequestSerializer,
        responses={200: ProductSerializer}
    )


def admin_change_category_decorator():
    return swagger_auto_schema(
        operation_summary="Change product category",
        operation_description="Only accessible to admin users.",
        tags=['admin.product.product'],
        request_body=ChangeCategoryRequestSerializer,
        responses={200: ProductSerializer}
    )


def admin_add_units_decorator():
    return swagger_auto_schema(
        operation_summary="Add multiple units",
        operation_description="Only accessible to admin users.",
        tags=['admin.product.product'],
        request_body=AddUnitsRequestSerializer,
        responses={200: ProductSerializer}
    )


def admin_remove_units_decorator():
    return swagger_auto_schema(
        operation_summary="Remove multiple units",
        operation_description="Only accessible to admin users.",
        tags=['admin.product.product'],
        request_body=RemoveUnitsRequestSerializer,
        responses={200: ProductSerializer}
    )


def admin_replace_units_decorator():
    return swagger_auto_schema(
        operation_summary="Replace all units",
        operation_description="Only accessible to admin users.",
        tags=['admin.product.product'],
        request_body=ReplaceUnitsRequestSerializer,
        responses={200: ProductSerializer}
    )


def admin_clear_units_decorator():
    return swagger_auto_schema(
        operation_summary="Clear all units",
        operation_description="Only accessible to admin users.",
        tags=['admin.product.product'],
        responses={200: ProductSerializer}
    )


def admin_add_unit_decorator():
    return swagger_auto_schema(
        operation_summary="Add single unit",
        operation_description="Only accessible to admin users.",
        tags=['admin.product.product'],
        request_body=SingleUnitRequestSerializer,
        responses={200: ProductSerializer}
    )


def admin_remove_unit_decorator():
    return swagger_auto_schema(
        operation_summary="Remove single unit",
        operation_description="Only accessible to admin users.",
        tags=['admin.product.product'],
        request_body=SingleUnitRequestSerializer,
        responses={200: ProductSerializer}
    )


# --------------------------- Regular User Decorators ---------------------------

def user_list_decorator():
    return swagger_auto_schema(
        operation_summary="List all products",
        operation_description="Accessible to authenticated users.",
        tags=['product.product'],
        manual_parameters=[
            openapi.Parameter('search', openapi.IN_QUERY, type=openapi.TYPE_STRING),
            openapi.Parameter('name', openapi.IN_QUERY, type=openapi.TYPE_STRING),
            openapi.Parameter('code', openapi.IN_QUERY, type=openapi.TYPE_STRING),
            openapi.Parameter('category', openapi.IN_QUERY, type=openapi.TYPE_INTEGER),
            openapi.Parameter('unit', openapi.IN_QUERY, type=openapi.TYPE_INTEGER),
        ],
        responses={200: ProductSerializer(many=True)}
    )


def user_retrieve_decorator():
    return swagger_auto_schema(
        operation_summary="Retrieve a product",
        operation_description="Accessible to authenticated users.",
        tags=['product.product'],
        responses={200: ProductSerializer}
    )


def user_change_name_decorator():
    return swagger_auto_schema(
        operation_summary="Change product name",
        operation_description="Accessible to authenticated users.",
        tags=['product.product'],
        request_body=ChangeNameRequestSerializer,
        responses={200: ProductSerializer}
    )


def user_change_code_decorator():
    return swagger_auto_schema(
        operation_summary="Change product code",
        operation_description="Accessible to authenticated users.",
        tags=['product.product'],
        request_body=ChangeCodeRequestSerializer,
        responses={200: ProductSerializer}
    )


def user_change_category_decorator():
    return swagger_auto_schema(
        operation_summary="Change product category",
        operation_description="Accessible to authenticated users.",
        tags=['product.product'],
        request_body=ChangeCategoryRequestSerializer,
        responses={200: ProductSerializer}
    )


def user_add_units_decorator():
    return swagger_auto_schema(
        operation_summary="Add multiple units",
        operation_description="Accessible to authenticated users.",
        tags=['product.product'],
        request_body=AddUnitsRequestSerializer,
        responses={200: ProductSerializer}
    )


def user_remove_units_decorator():
    return swagger_auto_schema(
        operation_summary="Remove multiple units",
        operation_description="Accessible to authenticated users.",
        tags=['product.product'],
        request_body=RemoveUnitsRequestSerializer,
        responses={200: ProductSerializer}
    )


def user_replace_units_decorator():
    return swagger_auto_schema(
        operation_summary="Replace all units",
        operation_description="Accessible to authenticated users.",
        tags=['product.product'],
        request_body=ReplaceUnitsRequestSerializer,
        responses={200: ProductSerializer}
    )


def user_clear_units_decorator():
    return swagger_auto_schema(
        operation_summary="Clear all units",
        operation_description="Accessible to authenticated users.",
        tags=['product.product'],
        responses={200: ProductSerializer}
    )


def user_add_unit_decorator():
    return swagger_auto_schema(
        operation_summary="Add single unit",
        operation_description="Accessible to authenticated users.",
        tags=['product.product'],
        request_body=SingleUnitRequestSerializer,
        responses={200: ProductSerializer}
    )


def user_remove_unit_decorator():
    return swagger_auto_schema(
        operation_summary="Remove single unit",
        operation_description="Accessible to authenticated users.",
        tags=['product.product'],
        request_body=SingleUnitRequestSerializer,
        responses={200: ProductSerializer}
    )