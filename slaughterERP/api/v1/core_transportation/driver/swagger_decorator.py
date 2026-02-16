# api/v1/core/driver/swagger_decorator.py
"""
All @swagger_auto_schema decorators for Driver endpoints.
Separated into admin and regular user versions.
"""

from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from django.utils.decorators import method_decorator

from apps.core.serializers import DriverSerializer
from .swagger import (
    AddContactsRequestSerializer,
    RemoveContactsRequestSerializer,
    ReplaceContactsRequestSerializer,
    SingleContactRequestSerializer,
)


# --------------------------- Admin Decorators ---------------------------

def admin_list_decorator():
    return swagger_auto_schema(
        operation_summary="List all drivers",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.transportation.driver'],
        manual_parameters=[
            openapi.Parameter('search', openapi.IN_QUERY, description="Search by contact name", type=openapi.TYPE_STRING),
            openapi.Parameter('contact', openapi.IN_QUERY, description="Filter by contact ID", type=openapi.TYPE_INTEGER),
        ],
        responses={200: DriverSerializer(many=True), 401: 'Unauthorized', 403: 'Forbidden'}
    )


def admin_retrieve_decorator():
    return swagger_auto_schema(
        operation_summary="Retrieve a driver",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.transportation.driver'],
        responses={200: DriverSerializer, 401: 'Unauthorized', 403: 'Forbidden', 404: 'Not Found'}
    )


def admin_create_decorator():
    return swagger_auto_schema(
        operation_summary="Create a new driver",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.transportation.driver'],
        request_body=DriverSerializer,
        responses={201: DriverSerializer, 400: 'Bad Request', 401: 'Unauthorized', 403: 'Forbidden'}
    )


def admin_update_decorator():
    return swagger_auto_schema(
        operation_summary="Fully update a driver",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.transportation.driver'],
        request_body=DriverSerializer,
        responses={200: DriverSerializer, 400: 'Bad Request', 401: 'Unauthorized', 403: 'Forbidden', 404: 'Not Found'}
    )


def admin_partial_update_decorator():
    return swagger_auto_schema(
        operation_summary="Partially update a driver",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.transportation.driver'],
        request_body=DriverSerializer,
        responses={200: DriverSerializer, 400: 'Bad Request', 401: 'Unauthorized', 403: 'Forbidden', 404: 'Not Found'}
    )


def admin_destroy_decorator():
    return swagger_auto_schema(
        operation_summary="Delete a driver",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.transportation.driver'],
        responses={204: 'No Content', 401: 'Unauthorized', 403: 'Forbidden', 404: 'Not Found'}
    )


def admin_add_contacts_decorator():
    return swagger_auto_schema(
        operation_summary="Add multiple contacts to driver",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.transportation.driver'],
        request_body=AddContactsRequestSerializer,
        responses={200: DriverSerializer, 400: 'Bad Request', 404: 'Not Found'}
    )


def admin_remove_contacts_decorator():
    return swagger_auto_schema(
        operation_summary="Remove multiple contacts from driver",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.transportation.driver'],
        request_body=RemoveContactsRequestSerializer,
        responses={200: DriverSerializer, 400: 'Bad Request', 404: 'Not Found'}
    )


def admin_replace_contacts_decorator():
    return swagger_auto_schema(
        operation_summary="Replace all contacts of driver",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.transportation.driver'],
        request_body=ReplaceContactsRequestSerializer,
        responses={200: DriverSerializer, 400: 'Bad Request', 404: 'Not Found'}
    )


def admin_clear_contacts_decorator():
    return swagger_auto_schema(
        operation_summary="Clear all contacts from driver",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.transportation.driver'],
        responses={200: DriverSerializer, 404: 'Not Found'}
    )


def admin_add_contact_decorator():
    return swagger_auto_schema(
        operation_summary="Add a single contact to driver",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.transportation.driver'],
        request_body=SingleContactRequestSerializer,
        responses={200: DriverSerializer, 400: 'Bad Request', 404: 'Not Found'}
    )


def admin_remove_contact_decorator():
    return swagger_auto_schema(
        operation_summary="Remove a single contact from driver",
        operation_description="Only accessible to admin users.",
        tags=['admin.core.transportation.driver'],
        request_body=SingleContactRequestSerializer,
        responses={200: DriverSerializer, 400: 'Bad Request', 404: 'Not Found'}
    )


# --------------------------- Regular User Decorators ---------------------------

def user_list_decorator():
    return swagger_auto_schema(
        operation_summary="List all drivers",
        operation_description="Accessible to authenticated users.",
        tags=['core.transportation.driver'],
        manual_parameters=[
            openapi.Parameter('search', openapi.IN_QUERY, description="Search by contact name", type=openapi.TYPE_STRING),
            openapi.Parameter('contact', openapi.IN_QUERY, description="Filter by contact ID", type=openapi.TYPE_INTEGER),
        ],
        responses={200: DriverSerializer(many=True), 401: 'Unauthorized'}
    )


def user_retrieve_decorator():
    return swagger_auto_schema(
        operation_summary="Retrieve a driver",
        operation_description="Accessible to authenticated users.",
        tags=['core.transportation.driver'],
        responses={200: DriverSerializer, 401: 'Unauthorized', 404: 'Not Found'}
    )


def user_create_decorator():
    return swagger_auto_schema(
        operation_summary="Create a new driver",
        operation_description="Accessible to authenticated users.",
        tags=['core.transportation.driver'],
        request_body=DriverSerializer,
        responses={201: DriverSerializer, 400: 'Bad Request', 401: 'Unauthorized'}
    )


def user_add_contacts_decorator():
    return swagger_auto_schema(
        operation_summary="Add multiple contacts to driver",
        operation_description="Accessible to authenticated users.",
        tags=['core.transportation.driver'],
        request_body=AddContactsRequestSerializer,
        responses={200: DriverSerializer, 400: 'Bad Request', 401: 'Unauthorized', 404: 'Not Found'}
    )


def user_remove_contacts_decorator():
    return swagger_auto_schema(
        operation_summary="Remove multiple contacts from driver",
        operation_description="Accessible to authenticated users.",
        tags=['core.transportation.driver'],
        request_body=RemoveContactsRequestSerializer,
        responses={200: DriverSerializer, 400: 'Bad Request', 401: 'Unauthorized', 404: 'Not Found'}
    )


def user_replace_contacts_decorator():
    return swagger_auto_schema(
        operation_summary="Replace all contacts of driver",
        operation_description="Accessible to authenticated users.",
        tags=['core.transportation.driver'],
        request_body=ReplaceContactsRequestSerializer,
        responses={200: DriverSerializer, 400: 'Bad Request', 401: 'Unauthorized', 404: 'Not Found'}
    )


def user_clear_contacts_decorator():
    return swagger_auto_schema(
        operation_summary="Clear all contacts from driver",
        operation_description="Accessible to authenticated users.",
        tags=['core.transportation.driver'],
        responses={200: DriverSerializer, 401: 'Unauthorized', 404: 'Not Found'}
    )


def user_add_contact_decorator():
    return swagger_auto_schema(
        operation_summary="Add a single contact to driver",
        operation_description="Accessible to authenticated users.",
        tags=['core.transportation.driver'],
        request_body=SingleContactRequestSerializer,
        responses={200: DriverSerializer, 400: 'Bad Request', 401: 'Unauthorized', 404: 'Not Found'}
    )


def user_remove_contact_decorator():
    return swagger_auto_schema(
        operation_summary="Remove a single contact from driver",
        operation_description="Accessible to authenticated users.",
        tags=['core.transportation.driver'],
        request_body=SingleContactRequestSerializer,
        responses={200: DriverSerializer, 400: 'Bad Request', 401: 'Unauthorized', 404: 'Not Found'}
    )