# api/v1/core/agriculture/swagger_decorator.py
"""
All @swagger_auto_schema decorators for Agriculture endpoints.
Separated into admin and regular user versions.
"""

from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from django.utils.decorators import method_decorator

from apps.core.serializers import AgricultureSerializer
from .swagger import ChangeNameRequestSerializer, ChangeCityRequestSerializer


# --------------------------- Admin Decorators ---------------------------

def admin_list_decorator():
    return swagger_auto_schema(
        operation_summary="List all agriculture entities",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.ownership.agriculture'],
        manual_parameters=[
            openapi.Parameter('search', openapi.IN_QUERY, description="Search by name or city name", type=openapi.TYPE_STRING),
            openapi.Parameter('name', openapi.IN_QUERY, description="Exact filter by name", type=openapi.TYPE_STRING),
            openapi.Parameter('city', openapi.IN_QUERY, description="Filter by city ID", type=openapi.TYPE_INTEGER),
        ],
        responses={200: AgricultureSerializer(many=True), 401: 'Unauthorized', 403: 'Forbidden'}
    )


def admin_retrieve_decorator():
    return swagger_auto_schema(
        operation_summary="Retrieve an agriculture entity",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.ownership.agriculture'],
        responses={200: AgricultureSerializer, 401: 'Unauthorized', 403: 'Forbidden', 404: 'Not Found'}
    )


def admin_create_decorator():
    return swagger_auto_schema(
        operation_summary="Create a new agriculture entity",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.ownership.agriculture'],
        request_body=AgricultureSerializer,
        responses={201: AgricultureSerializer, 400: 'Bad Request', 401: 'Unauthorized', 403: 'Forbidden'}
    )


def admin_update_decorator():
    return swagger_auto_schema(
        operation_summary="Fully update an agriculture entity",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.ownership.agriculture'],
        request_body=AgricultureSerializer,
        responses={200: AgricultureSerializer, 400: 'Bad Request', 401: 'Unauthorized', 403: 'Forbidden', 404: 'Not Found'}
    )


def admin_partial_update_decorator():
    return swagger_auto_schema(
        operation_summary="Partially update an agriculture entity",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.ownership.agriculture'],
        request_body=AgricultureSerializer,
        responses={200: AgricultureSerializer, 400: 'Bad Request', 401: 'Unauthorized', 403: 'Forbidden', 404: 'Not Found'}
    )


def admin_destroy_decorator():
    return swagger_auto_schema(
        operation_summary="Delete an agriculture entity",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.ownership.agriculture'],
        responses={204: 'No Content', 401: 'Unauthorized', 403: 'Forbidden', 404: 'Not Found'}
    )


def admin_change_name_decorator():
    return swagger_auto_schema(
        operation_summary="Change agriculture name",
        operation_description="Only accessible to admin users. Updates only the name field and regenerates slug.",
        tags=['admin.core.ownership.agriculture'],
        request_body=ChangeNameRequestSerializer,
        responses={200: AgricultureSerializer, 400: 'Bad Request', 404: 'Not Found'}
    )


def admin_change_city_decorator():
    return swagger_auto_schema(
        operation_summary="Change city association",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.ownership.agriculture'],
        request_body=ChangeCityRequestSerializer,
        responses={200: AgricultureSerializer, 400: 'Bad Request', 404: 'Not Found'}
    )


# --------------------------- Regular User Decorators ---------------------------

def user_list_decorator():
    return swagger_auto_schema(
        operation_summary="List all agriculture entities",
        operation_description="Accessible to authenticated users.",
        tags=['core.ownership.agriculture'],
        manual_parameters=[
            openapi.Parameter('search', openapi.IN_QUERY, description="Search by name or city name", type=openapi.TYPE_STRING),
            openapi.Parameter('name', openapi.IN_QUERY, description="Exact filter by name", type=openapi.TYPE_STRING),
            openapi.Parameter('city', openapi.IN_QUERY, description="Filter by city ID", type=openapi.TYPE_INTEGER),
        ],
        responses={200: AgricultureSerializer(many=True), 401: 'Unauthorized'}
    )


def user_retrieve_decorator():
    return swagger_auto_schema(
        operation_summary="Retrieve an agriculture entity",
        operation_description="Accessible to authenticated users.",
        tags=['core.ownership.agriculture'],
        responses={200: AgricultureSerializer, 401: 'Unauthorized', 404: 'Not Found'}
    )


def user_create_decorator():
    return swagger_auto_schema(
        operation_summary="Create a new agriculture entity",
        operation_description="Accessible to authenticated users.",
        tags=['core.ownership.agriculture'],
        request_body=AgricultureSerializer,
        responses={201: AgricultureSerializer, 400: 'Bad Request', 401: 'Unauthorized'}
    )


def user_change_name_decorator():
    return swagger_auto_schema(
        operation_summary="Change agriculture name",
        operation_description="Accessible to authenticated users. Updates only the name field and regenerates slug.",
        tags=['core.ownership.agriculture'],
        request_body=ChangeNameRequestSerializer,
        responses={200: AgricultureSerializer, 400: 'Bad Request', 401: 'Unauthorized', 404: 'Not Found'}
    )


def user_change_city_decorator():
    return swagger_auto_schema(
        operation_summary="Change city association",
        operation_description="Accessible to authenticated users.",
        tags=['core.ownership.agriculture'],
        request_body=ChangeCityRequestSerializer,
        responses={200: AgricultureSerializer, 400: 'Bad Request', 401: 'Unauthorized', 404: 'Not Found'}
    )