# api/v1/core/city/swagger_decorator.py
"""
All @swagger_auto_schema decorators for City endpoints.
Separated into admin and regular user versions.
"""

from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from django.utils.decorators import method_decorator

from apps.core.serializers import CitySerializer
from .swagger import ChangeNameRequestSerializer, ChangeCarCodeRequestSerializer


# --------------------------- Admin Decorators ---------------------------

def admin_list_decorator():
    return swagger_auto_schema(
        operation_summary="List all cities",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.ownership.cities'],
        manual_parameters=[
            openapi.Parameter('search', openapi.IN_QUERY, description="Search by name or car_code", type=openapi.TYPE_STRING),
            openapi.Parameter('name', openapi.IN_QUERY, description="Exact filter by name", type=openapi.TYPE_STRING),
            openapi.Parameter('car_code', openapi.IN_QUERY, description="Exact filter by car_code", type=openapi.TYPE_INTEGER),
        ],
        responses={200: CitySerializer(many=True), 401: 'Unauthorized', 403: 'Forbidden'}
    )


def admin_retrieve_decorator():
    return swagger_auto_schema(
        operation_summary="Retrieve a city",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.ownership.cities'],
        responses={200: CitySerializer, 401: 'Unauthorized', 403: 'Forbidden', 404: 'Not Found'}
    )


def admin_create_decorator():
    return swagger_auto_schema(
        operation_summary="Create a new city",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.ownership.cities'],
        request_body=CitySerializer,
        responses={201: CitySerializer, 400: 'Bad Request', 401: 'Unauthorized', 403: 'Forbidden'}
    )


def admin_update_decorator():
    return swagger_auto_schema(
        operation_summary="Fully update a city",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.ownership.cities'],
        request_body=CitySerializer,
        responses={200: CitySerializer, 400: 'Bad Request', 401: 'Unauthorized', 403: 'Forbidden', 404: 'Not Found'}
    )


def admin_partial_update_decorator():
    return swagger_auto_schema(
        operation_summary="Partially update a city",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.ownership.cities'],
        request_body=CitySerializer,
        responses={200: CitySerializer, 400: 'Bad Request', 401: 'Unauthorized', 403: 'Forbidden', 404: 'Not Found'}
    )


def admin_destroy_decorator():
    return swagger_auto_schema(
        operation_summary="Delete a city",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.ownership.cities'],
        responses={204: 'No Content', 401: 'Unauthorized', 403: 'Forbidden', 404: 'Not Found'}
    )


def admin_change_name_decorator():
    return swagger_auto_schema(
        operation_summary="Change city name",
        operation_description="Only accessible to admin users. Updates only the name field and regenerates slug.",
        tags=['admin.core.ownership.cities'],
        request_body=ChangeNameRequestSerializer,
        responses={200: CitySerializer, 400: 'Bad Request', 404: 'Not Found'}
    )


def admin_change_car_code_decorator():
    return swagger_auto_schema(
        operation_summary="Change city car code",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.ownership.cities'],
        request_body=ChangeCarCodeRequestSerializer,
        responses={200: CitySerializer, 400: 'Bad Request', 404: 'Not Found'}
    )


# --------------------------- Regular User Decorators ---------------------------

def user_list_decorator():
    return swagger_auto_schema(
        operation_summary="List all cities",
        operation_description="Accessible to authenticated users.",
        tags=['core.ownership.cities'],
        manual_parameters=[
            openapi.Parameter('search', openapi.IN_QUERY, description="Search by name or car_code", type=openapi.TYPE_STRING),
            openapi.Parameter('name', openapi.IN_QUERY, description="Exact filter by name", type=openapi.TYPE_STRING),
            openapi.Parameter('car_code', openapi.IN_QUERY, description="Exact filter by car_code", type=openapi.TYPE_INTEGER),
        ],
        responses={200: CitySerializer(many=True), 401: 'Unauthorized'}
    )


def user_retrieve_decorator():
    return swagger_auto_schema(
        operation_summary="Retrieve a city",
        operation_description="Accessible to authenticated users.",
        tags=['core.ownership.cities'],
        responses={200: CitySerializer, 401: 'Unauthorized', 404: 'Not Found'}
    )


def user_create_decorator():
    return swagger_auto_schema(
        operation_summary="Create a new city",
        operation_description="Accessible to authenticated users.",
        tags=['core.ownership.cities'],
        request_body=CitySerializer,
        responses={201: CitySerializer, 400: 'Bad Request', 401: 'Unauthorized'}
    )


def user_change_name_decorator():
    return swagger_auto_schema(
        operation_summary="Change city name",
        operation_description="Accessible to authenticated users. Updates only the name field and regenerates slug.",
        tags=['core.ownership.cities'],
        request_body=ChangeNameRequestSerializer,
        responses={200: CitySerializer, 400: 'Bad Request', 401: 'Unauthorized', 404: 'Not Found'}
    )


def user_change_car_code_decorator():
    return swagger_auto_schema(
        operation_summary="Change city car code",
        operation_description="Accessible to authenticated users.",
        tags=['core.ownership.cities'],
        request_body=ChangeCarCodeRequestSerializer,
        responses={200: CitySerializer, 400: 'Bad Request', 401: 'Unauthorized', 404: 'Not Found'}
    )