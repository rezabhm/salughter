# api/v1/product/product_category/swagger_decorator.py
"""
All swagger decorators for ProductCategory endpoints.
"""

from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from django.utils.decorators import method_decorator

from apps.product.serializers import ProductCategorySerializer
from .swagger import ChangeNameRequestSerializer


# Admin Decorators
def admin_list_decorator():
    return swagger_auto_schema(
        operation_summary="List all product categories",
        operation_description="Only accessible to admin users.",
        tags=['admin.product.product_category'],
        manual_parameters=[
            openapi.Parameter('search', openapi.IN_QUERY, description="Search by name", type=openapi.TYPE_STRING),
            openapi.Parameter('name', openapi.IN_QUERY, description="Exact filter by name", type=openapi.TYPE_STRING),
        ],
        responses={200: ProductCategorySerializer(many=True)}
    )


def admin_retrieve_decorator():
    return swagger_auto_schema(
        operation_summary="Retrieve a product category",
        operation_description="Only accessible to admin users.",
        tags=['admin.product.product_category'],
        responses={200: ProductCategorySerializer}
    )


def admin_create_decorator():
    return swagger_auto_schema(
        operation_summary="Create a new product category",
        operation_description="Only accessible to admin users.",
        tags=['admin.product.product_category'],
        request_body=ProductCategorySerializer,
        responses={201: ProductCategorySerializer}
    )


def admin_update_decorator():
    return swagger_auto_schema(
        operation_summary="Fully update a product category",
        operation_description="Only accessible to admin users.",
        tags=['admin.product.product_category'],
        request_body=ProductCategorySerializer,
        responses={200: ProductCategorySerializer}
    )


def admin_partial_update_decorator():
    return swagger_auto_schema(
        operation_summary="Partially update a product category",
        operation_description="Only accessible to admin users.",
        tags=['admin.product.product_category'],
        request_body=ProductCategorySerializer,
        responses={200: ProductCategorySerializer}
    )


def admin_destroy_decorator():
    return swagger_auto_schema(
        operation_summary="Delete a product category",
        operation_description="Only accessible to admin users. Returns 409 if category is in use.",
        tags=['admin.product.product_category'],
        responses={
            204: 'No Content',
            409: openapi.Response('Cannot delete: category is assigned to products or cars')
        }
    )


def admin_change_name_decorator():
    return swagger_auto_schema(
        operation_summary="Change category name",
        operation_description="Only accessible to admin users. Regenerates slug.",
        tags=['admin.product.product_category'],
        request_body=ChangeNameRequestSerializer,
        responses={200: ProductCategorySerializer}
    )


# User Decorators
def user_list_decorator():
    return swagger_auto_schema(
        operation_summary="List all product categories",
        operation_description="Accessible to authenticated users.",
        tags=['product.product_category'],
        manual_parameters=[
            openapi.Parameter('search', openapi.IN_QUERY, type=openapi.TYPE_STRING),
            openapi.Parameter('name', openapi.IN_QUERY, type=openapi.TYPE_STRING),
        ],
        responses={200: ProductCategorySerializer(many=True)}
    )


def user_retrieve_decorator():
    return swagger_auto_schema(
        operation_summary="Retrieve a product category",
        operation_description="Accessible to authenticated users.",
        tags=['product.product_category'],
        responses={200: ProductCategorySerializer}
    )


def user_change_name_decorator():
    return swagger_auto_schema(
        operation_summary="Change category name",
        operation_description="Accessible to authenticated users. Regenerates slug.",
        tags=['product.product_category'],
        request_body=ChangeNameRequestSerializer,
        responses={200: ProductCategorySerializer}
    )