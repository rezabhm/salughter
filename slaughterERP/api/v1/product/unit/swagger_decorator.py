# api/v1/product/unit/swagger_decorator.py
"""
All @swagger_auto_schema decorators for Unit endpoints.
Separated into admin and regular user versions.
"""

from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from django.utils.decorators import method_decorator

from apps.product.serializers import UnitSerializer
from .swagger import ChangeNameRequestSerializer


# --------------------------- Admin Decorators ---------------------------

def admin_list_decorator():
    return swagger_auto_schema(
        operation_summary="List all units",
        operation_description="Only accessible to admin users.",
        tags=['admin.product.unit'],
        manual_parameters=[
            openapi.Parameter('search', openapi.IN_QUERY, description="Search by name", type=openapi.TYPE_STRING),
            openapi.Parameter('name', openapi.IN_QUERY, description="Exact filter by name", type=openapi.TYPE_STRING),
        ],
        responses={200: UnitSerializer(many=True)}
    )


def admin_retrieve_decorator():
    return swagger_auto_schema(
        operation_summary="Retrieve a unit",
        operation_description="Only accessible to admin users.",
        tags=['admin.product.unit'],
        responses={200: UnitSerializer, 404: 'Not Found'}
    )


def admin_create_decorator():
    return swagger_auto_schema(
        operation_summary="Create a new unit",
        operation_description="Only accessible to admin users.",
        tags=['admin.product.unit'],
        request_body=UnitSerializer,
        responses={201: UnitSerializer}
    )


def admin_update_decorator():
    return swagger_auto_schema(
        operation_summary="Fully update a unit",
        operation_description="Only accessible to admin users.",
        tags=['admin.product.unit'],
        request_body=UnitSerializer,
        responses={200: UnitSerializer}
    )


def admin_partial_update_decorator():
    return swagger_auto_schema(
        operation_summary="Partially update a unit",
        operation_description="Only accessible to admin users.",
        tags=['admin.product.unit'],
        request_body=UnitSerializer,
        responses={200: UnitSerializer}
    )


def admin_destroy_decorator():
    return swagger_auto_schema(
        operation_summary="Delete a unit",
        operation_description="Only accessible to admin users.",
        tags=['admin.product.unit'],
        responses={204: 'No Content'}
    )


def admin_change_name_decorator():
    return swagger_auto_schema(
        operation_summary="Change unit name",
        operation_description="Only accessible to admin users. Updates name and regenerates slug.",
        tags=['admin.product.unit'],
        request_body=ChangeNameRequestSerializer,
        responses={200: UnitSerializer}
    )


# --------------------------- Regular User Decorators ---------------------------

def user_list_decorator():
    return swagger_auto_schema(
        operation_summary="List all units",
        operation_description="Accessible to authenticated users.",
        tags=['product.unit'],
        manual_parameters=[
            openapi.Parameter('search', openapi.IN_QUERY, description="Search by name", type=openapi.TYPE_STRING),
            openapi.Parameter('name', openapi.IN_QUERY, description="Exact filter by name", type=openapi.TYPE_STRING),
        ],
        responses={200: UnitSerializer(many=True)}
    )


def user_retrieve_decorator():
    return swagger_auto_schema(
        operation_summary="Retrieve a unit",
        operation_description="Accessible to authenticated users.",
        tags=['product.unit'],
        responses={200: UnitSerializer, 404: 'Not Found'}
    )


def user_create_decorator():
    return swagger_auto_schema(
        operation_summary="Create a new unit",
        operation_description="Accessible to authenticated users.",
        tags=['product.unit'],
        request_body=UnitSerializer,
        responses={201: UnitSerializer}
    )


def user_change_name_decorator():
    return swagger_auto_schema(
        operation_summary="Change unit name",
        operation_description="Accessible to authenticated users. Updates name and regenerates slug.",
        tags=['product.unit'],
        request_body=ChangeNameRequestSerializer,
        responses={200: UnitSerializer}
    )