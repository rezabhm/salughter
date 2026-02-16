# api/v1/accounts/user/swagger_decorator.py
"""
All @swagger_auto_schema decorators for User endpoints.
Separated into admin and regular user versions.
"""

from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from django.utils.decorators import method_decorator

from apps.accounts.serializers import CustomUserSerializer
from .swagger import (
    AddRolesRequestSerializer,
    RemoveRolesRequestSerializer,
    ReplaceRolesRequestSerializer,
    SingleRoleRequestSerializer,
)


# --------------------------- Admin Decorators ---------------------------

def admin_list_decorator():
    return swagger_auto_schema(
        operation_summary="List all users",
        operation_description="Only accessible to admin users. Retrieves a paginated list of all users with optional search and filtering.",
        tags=['admin.accounts.users'],
        manual_parameters=[
            openapi.Parameter('search', openapi.IN_QUERY, description="Search by username, first_name, last_name, email", type=openapi.TYPE_STRING),
            openapi.Parameter('username', openapi.IN_QUERY, description="Exact filter by username", type=openapi.TYPE_STRING),
            openapi.Parameter('email', openapi.IN_QUERY, description="Exact filter by email", type=openapi.TYPE_STRING),
            openapi.Parameter('roles', openapi.IN_QUERY, description="Filter by role IDs (comma-separated)", type=openapi.TYPE_STRING),
        ],
        responses={
            200: CustomUserSerializer(many=True),
            401: 'Unauthorized',
            403: 'Forbidden',
        }
    )


def admin_retrieve_decorator():
    return swagger_auto_schema(
        operation_summary="Retrieve a user",
        operation_description="Only accessible to admin users.",
        tags=['admin.accounts.users'],
        responses={
            200: CustomUserSerializer,
            401: 'Unauthorized',
            403: 'Forbidden',
            404: 'Not Found',
        }
    )


def admin_create_decorator():
    return swagger_auto_schema(
        operation_summary="Create a new user",
        operation_description="Only accessible to admin users. Default password is set to '1234'.",
        tags=['admin.accounts.users'],
        request_body=CustomUserSerializer,
        responses={
            201: CustomUserSerializer,
            400: 'Bad Request',
            401: 'Unauthorized',
            403: 'Forbidden',
        }
    )


def admin_update_decorator():
    return swagger_auto_schema(
        operation_summary="Fully update a user",
        operation_description="Only accessible to admin users.",
        tags=['admin.accounts.users'],
        request_body=CustomUserSerializer,
        responses={
            200: CustomUserSerializer,
            400: 'Bad Request',
            401: 'Unauthorized',
            403: 'Forbidden',
            404: 'Not Found',
        }
    )


def admin_partial_update_decorator():
    return swagger_auto_schema(
        operation_summary="Partially update a user",
        operation_description="Only accessible to admin users.",
        tags=['admin.accounts.users'],
        request_body=CustomUserSerializer,
        responses={
            200: CustomUserSerializer,
            400: 'Bad Request',
            401: 'Unauthorized',
            403: 'Forbidden',
            404: 'Not Found',
        }
    )


def admin_destroy_decorator():
    return swagger_auto_schema(
        operation_summary="Delete a user",
        operation_description="Only accessible to admin users.",
        tags=['admin.accounts.users'],
        responses={
            204: 'No Content',
            401: 'Unauthorized',
            403: 'Forbidden',
            404: 'Not Found',
        }
    )


def admin_add_roles_decorator():
    return swagger_auto_schema(
        operation_summary="Add multiple roles to user",
        operation_description="Only accessible to admin users.",
        tags=['admin.accounts.users'],
        request_body=AddRolesRequestSerializer,
        responses={200: CustomUserSerializer, 400: 'Bad Request', 404: 'Not Found'}
    )


def admin_remove_roles_decorator():
    return swagger_auto_schema(
        operation_summary="Remove multiple roles from user",
        operation_description="Only accessible to admin users.",
        tags=['admin.accounts.users'],
        request_body=RemoveRolesRequestSerializer,
        responses={200: CustomUserSerializer, 400: 'Bad Request', 404: 'Not Found'}
    )


def admin_replace_roles_decorator():
    return swagger_auto_schema(
        operation_summary="Replace all roles of user",
        operation_description="Only accessible to admin users.",
        tags=['admin.accounts.users'],
        request_body=ReplaceRolesRequestSerializer,
        responses={200: CustomUserSerializer, 400: 'Bad Request', 404: 'Not Found'}
    )


def admin_clear_roles_decorator():
    return swagger_auto_schema(
        operation_summary="Clear all roles from user",
        operation_description="Only accessible to admin users.",
        tags=['admin.accounts.users'],
        responses={200: CustomUserSerializer, 404: 'Not Found'}
    )


def admin_add_role_decorator():
    return swagger_auto_schema(
        operation_summary="Add a single role to user",
        operation_description="Only accessible to admin users.",
        tags=['admin.accounts.users'],
        request_body=SingleRoleRequestSerializer,
        responses={200: CustomUserSerializer, 400: 'Bad Request', 404: 'Not Found'}
    )


def admin_remove_role_decorator():
    return swagger_auto_schema(
        operation_summary="Remove a single role from user",
        operation_description="Only accessible to admin users.",
        tags=['admin.accounts.users'],
        request_body=SingleRoleRequestSerializer,
        responses={200: CustomUserSerializer, 400: 'Bad Request', 404: 'Not Found'}
    )


# --------------------------- Regular User Decorators ---------------------------

def user_retrieve_decorator():
    return swagger_auto_schema(
        operation_summary="Retrieve own profile",
        operation_description="Accessible to authenticated users. Username must match the authenticated user.",
        tags=['accounts.users'],
        responses={
            200: CustomUserSerializer,
            401: 'Unauthorized',
            403: 'Forbidden - You can only access your own profile',
            404: 'Not Found'
        }
    )


def user_update_decorator():
    return swagger_auto_schema(
        operation_summary="Fully update own profile",
        operation_description="Accessible to authenticated users. Username must match the authenticated user.",
        tags=['accounts.users'],
        request_body=CustomUserSerializer,
        responses={
            200: CustomUserSerializer,
            400: 'Bad Request',
            401: 'Unauthorized',
            403: 'Forbidden - You can only update your own profile',
            404: 'Not Found'
        }
    )


def user_partial_update_decorator():
    return swagger_auto_schema(
        operation_summary="Partially update own profile",
        operation_description="Accessible to authenticated users. Username must match the authenticated user.",
        tags=['accounts.users'],
        request_body=CustomUserSerializer,
        responses={
            200: CustomUserSerializer,
            400: 'Bad Request',
            401: 'Unauthorized',
            403: 'Forbidden - You can only update your own profile',
            404: 'Not Found'
        }
    )