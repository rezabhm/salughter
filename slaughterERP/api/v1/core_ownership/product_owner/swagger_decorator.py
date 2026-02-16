# api/v1/core/product_owner/swagger_decorator.py
"""
All @swagger_auto_schema decorators for ProductOwner endpoints.
Separated into admin and regular user versions.
"""

from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from django.utils.decorators import method_decorator

from apps.core.serializers import ProductOwnerSerializer
from .swagger import ChangeContactRequestSerializer


# --------------------------- Admin Decorators ---------------------------

def admin_list_decorator():
    return swagger_auto_schema(
        operation_summary="List all product owners",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.ownership.product_owner'],
        manual_parameters=[
            openapi.Parameter('search', openapi.IN_QUERY, description="Search by contact name", type=openapi.TYPE_STRING),
            openapi.Parameter('contact', openapi.IN_QUERY, description="Filter by contact ID", type=openapi.TYPE_INTEGER),
        ],
        responses={200: ProductOwnerSerializer(many=True), 401: 'Unauthorized', 403: 'Forbidden'}
    )


def admin_retrieve_decorator():
    return swagger_auto_schema(
        operation_summary="Retrieve a product owner",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.ownership.product_owner'],
        responses={200: ProductOwnerSerializer, 401: 'Unauthorized', 403: 'Forbidden', 404: 'Not Found'}
    )


def admin_create_decorator():
    return swagger_auto_schema(
        operation_summary="Create a new product owner",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.ownership.product_owner'],
        request_body=ProductOwnerSerializer,
        responses={201: ProductOwnerSerializer, 400: 'Bad Request', 401: 'Unauthorized', 403: 'Forbidden'}
    )


def admin_update_decorator():
    return swagger_auto_schema(
        operation_summary="Fully update a product owner",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.ownership.product_owner'],
        request_body=ProductOwnerSerializer,
        responses={200: ProductOwnerSerializer, 400: 'Bad Request', 401: 'Unauthorized', 403: 'Forbidden', 404: 'Not Found'}
    )


def admin_partial_update_decorator():
    return swagger_auto_schema(
        operation_summary="Partially update a product owner",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.ownership.product_owner'],
        request_body=ProductOwnerSerializer,
        responses={200: ProductOwnerSerializer, 400: 'Bad Request', 401: 'Unauthorized', 403: 'Forbidden', 404: 'Not Found'}
    )


def admin_destroy_decorator():
    return swagger_auto_schema(
        operation_summary="Delete a product owner",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.ownership.product_owner'],
        responses={204: 'No Content', 401: 'Unauthorized', 403: 'Forbidden', 404: 'Not Found'}
    )


def admin_change_contact_decorator():
    return swagger_auto_schema(
        operation_summary="Change contact association",
        operation_description="Only accessible to admin users. Updates the contact and regenerates slug.",
        tags=['admin.core.ownership.product_owner'],
        request_body=ChangeContactRequestSerializer,
        responses={200: ProductOwnerSerializer, 400: 'Bad Request', 404: 'Not Found'}
    )


# --------------------------- Regular User Decorators ---------------------------

def user_list_decorator():
    return swagger_auto_schema(
        operation_summary="List all product owners",
        operation_description="Accessible to authenticated users.",
        tags=['core.ownership.product_owner'],
        manual_parameters=[
            openapi.Parameter('search', openapi.IN_QUERY, description="Search by contact name", type=openapi.TYPE_STRING),
            openapi.Parameter('contact', openapi.IN_QUERY, description="Filter by contact ID", type=openapi.TYPE_INTEGER),
        ],
        responses={200: ProductOwnerSerializer(many=True), 401: 'Unauthorized'}
    )


def user_retrieve_decorator():
    return swagger_auto_schema(
        operation_summary="Retrieve a product owner",
        operation_description="Accessible to authenticated users.",
        tags=['core.ownership.product_owner'],
        responses={200: ProductOwnerSerializer, 401: 'Unauthorized', 404: 'Not Found'}
    )


def user_create_decorator():
    return swagger_auto_schema(
        operation_summary="Create a new product owner",
        operation_description="Accessible to authenticated users.",
        tags=['core.ownership.product_owner'],
        request_body=ProductOwnerSerializer,
        responses={201: ProductOwnerSerializer, 400: 'Bad Request', 401: 'Unauthorized'}
    )


def user_change_contact_decorator():
    return swagger_auto_schema(
        operation_summary="Change contact association",
        operation_description="Accessible to authenticated users. Updates the contact and regenerates slug.",
        tags=['core.ownership.product_owner'],
        request_body=ChangeContactRequestSerializer,
        responses={200: ProductOwnerSerializer, 400: 'Bad Request', 401: 'Unauthorized', 404: 'Not Found'}
    )