# api/v1/accounts/contact/swagger_decorator.py
"""
Complete and detailed Swagger decorators for Contact API.

All decorators include:
- Detailed operation_description mentioning access level (admin/authenticated)
- Full responses (200/201/400/401/403/404) with examples
- manual_parameters for path/query params
- Proper request_body schema
"""

from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from apps.accounts.serializers import ContactSerializer
from .swagger import ChangeNameRequestSerializer, UnitIdsRequestSerializer, SingleUnitRequestSerializer


# =============================================================================
# Admin View Decorators - Full detail like your original code
# =============================================================================

def admin_create():
    return swagger_auto_schema(
        operation_summary='Create a new contact',
        operation_description='Creates a new contact with a unique name and optional unit associations. Only accessible to admin users.',
        tags=['admin.accounts.contacts'],
        request_body=ContactSerializer,
        responses={
            201: ContactSerializer,
            400: openapi.Response('Invalid input data', examples={'application/json': {'detail': 'Invalid data'}}),
            401: openapi.Response('Unauthorized', examples={'application/json': {'detail': 'Authentication credentials were not provided.'}}),
            403: openapi.Response('Permission denied', examples={'application/json': {'detail': 'You do not have permission to perform this action.'}}),
        }
    )


def admin_retrieve():
    return swagger_auto_schema(
        operation_summary='Retrieve a contact',
        operation_description='Retrieves details of a specific contact by its slug. Only accessible to admin users.',
        tags=['admin.accounts.contacts'],
        manual_parameters=[
            openapi.Parameter('slug', openapi.IN_PATH, type=openapi.TYPE_STRING, description='Slug of the contact to retrieve.', required=True)
        ],
        responses={
            200: ContactSerializer,
            401: openapi.Response('Unauthorized', examples={'application/json': {'detail': 'Authentication credentials were not provided.'}}),
            403: openapi.Response('Permission denied', examples={'application/json': {'detail': 'You do not have permission to perform this action.'}}),
            404: openapi.Response('Not found', examples={'application/json': {'detail': 'Not found.'}}),
        }
    )


def admin_update():
    return swagger_auto_schema(
        operation_summary='Fully update a contact',
        operation_description='Updates all fields of a contact identified by its slug. Only accessible to admin users.',
        tags=['admin.accounts.contacts'],
        manual_parameters=[
            openapi.Parameter('slug', openapi.IN_PATH, type=openapi.TYPE_STRING, description='Slug of the contact to update.', required=True)
        ],
        request_body=ContactSerializer,
        responses={
            200: ContactSerializer,
            400: openapi.Response('Invalid input data', examples={'application/json': {'detail': 'Invalid data'}}),
            401: openapi.Response('Unauthorized', examples={'application/json': {'detail': 'Authentication credentials were not provided.'}}),
            403: openapi.Response('Permission denied', examples={'application/json': {'detail': 'You do not have permission to perform this action.'}}),
            404: openapi.Response('Not found', examples={'application/json': {'detail': 'Not found.'}}),
        }
    )


def admin_partial_update():
    return swagger_auto_schema(
        operation_summary='Partially update a contact',
        operation_description='Updates specific fields of a contact identified by its slug. Only accessible to admin users.',
        tags=['admin.accounts.contacts'],
        manual_parameters=[
            openapi.Parameter('slug', openapi.IN_PATH, type=openapi.TYPE_STRING, description='Slug of the contact to partially update.', required=True)
        ],
        request_body=ContactSerializer,
        responses={
            200: ContactSerializer,
            400: openapi.Response('Invalid input data', examples={'application/json': {'detail': 'Invalid data'}}),
            401: openapi.Response('Unauthorized', examples={'application/json': {'detail': 'Authentication credentials were not provided.'}}),
            403: openapi.Response('Permission denied', examples={'application/json': {'detail': 'You do not have permission to perform this action.'}}),
            404: openapi.Response('Not found', examples={'application/json': {'detail': 'Not found.'}}),
        }
    )


def admin_destroy():
    return swagger_auto_schema(
        operation_summary='Delete a contact',
        operation_description='Deletes a contact by its slug. Only accessible to admin users.',
        tags=['admin.accounts.contacts'],
        manual_parameters=[
            openapi.Parameter('slug', openapi.IN_PATH, type=openapi.TYPE_STRING, description='Slug of the contact to delete.', required=True)
        ],
        responses={
            204: openapi.Response('Contact successfully deleted.'),
            401: openapi.Response('Unauthorized', examples={'application/json': {'detail': 'Authentication credentials were not provided.'}}),
            403: openapi.Response('Permission denied', examples={'application/json': {'detail': 'You do not have permission to perform this action.'}}),
            404: openapi.Response('Not found', examples={'application/json': {'detail': 'Not found.'}}),
        }
    )


def admin_list():
    return swagger_auto_schema(
        operation_summary='List all contacts',
        operation_description='Retrieves a list of all contacts with optional filtering and searching by name or units. Only accessible to admin users.',
        tags=['admin.accounts.contacts'],
        manual_parameters=[
            openapi.Parameter('search', openapi.IN_QUERY, type=openapi.TYPE_STRING, description='Search contacts by name.'),
            openapi.Parameter('name', openapi.IN_QUERY, type=openapi.TYPE_STRING, description='Filter contacts by exact name.'),
            openapi.Parameter('units', openapi.IN_QUERY, type=openapi.TYPE_STRING, description='Filter contacts by unit IDs (comma-separated).'),
        ],
        responses={
            200: ContactSerializer(many=True),
            401: openapi.Response('Unauthorized', examples={'application/json': {'detail': 'Authentication credentials were not provided.'}}),
            403: openapi.Response('Permission denied', examples={'application/json': {'detail': 'You do not have permission to perform this action.'}}),
        }
    )


def change_name():
    return swagger_auto_schema(
        operation_summary='Change contact name',
        operation_description='Changes only the name of a contact. Validates uniqueness. Only accessible to admin users.',
        tags=['admin.accounts.contacts'],
        manual_parameters=[
            openapi.Parameter('slug', openapi.IN_PATH, type=openapi.TYPE_STRING, description='Slug of the contact to update.', required=True)
        ],
        request_body=ChangeNameRequestSerializer,
        responses={
            200: ContactSerializer,
            400: openapi.Response('Invalid name or already exists', examples={'application/json': {'message': 'A contact with this name already exists'}}),
            401: openapi.Response('Unauthorized', examples={'application/json': {'detail': 'Authentication credentials were not provided.'}}),
            403: openapi.Response('Permission denied', examples={'application/json': {'detail': 'You do not have permission to perform this action.'}}),
            404: openapi.Response('Not found', examples={'application/json': {'detail': 'Not found.'}}),
        }
    )


def add_units():
    return swagger_auto_schema(
        operation_summary='Add units to a contact',
        operation_description='Adds one or more units to a contact. Only accessible to admin users.',
        tags=['admin.accounts.contacts'],
        manual_parameters=[
            openapi.Parameter('slug', openapi.IN_PATH, type=openapi.TYPE_STRING, description='Slug of the contact.', required=True)
        ],
        request_body=UnitIdsRequestSerializer,
        responses={
            200: ContactSerializer,
            400: openapi.Response('Invalid unit IDs', examples={'application/json': {'message': 'One or more unit IDs are invalid'}}),
            401: openapi.Response('Unauthorized', examples={'application/json': {'detail': 'Authentication credentials were not provided.'}}),
            403: openapi.Response('Permission denied', examples={'application/json': {'detail': 'You do not have permission to perform this action.'}}),
            404: openapi.Response('Not found', examples={'application/json': {'message': 'Contact or units not found.'}}),
        }
    )


def remove_units():
    return swagger_auto_schema(
        operation_summary='Remove units from a contact',
        operation_description='Removes one or more units from a contact. Only accessible to admin users.',
        tags=['admin.accounts.contacts'],
        manual_parameters=[
            openapi.Parameter('slug', openapi.IN_PATH, type=openapi.TYPE_STRING, description='Slug of the contact.', required=True)
        ],
        request_body=UnitIdsRequestSerializer,
        responses={
            200: ContactSerializer,
            400: openapi.Response('Invalid unit IDs', examples={'application/json': {'message': 'Invalid request data'}}),
            401: openapi.Response('Unauthorized', examples={'application/json': {'detail': 'Authentication credentials were not provided.'}}),
            403: openapi.Response('Permission denied', examples={'application/json': {'detail': 'You do not have permission to perform this action.'}}),
            404: openapi.Response('Not found', examples={'application/json': {'message': 'Contact not found.'}}),
        }
    )


def replace_units():
    return swagger_auto_schema(
        operation_summary='Replace all units of a contact',
        operation_description='Clears current units and assigns a new list. Only accessible to admin users.',
        tags=['admin.accounts.contacts'],
        manual_parameters=[
            openapi.Parameter('slug', openapi.IN_PATH, type=openapi.TYPE_STRING, description='Slug of the contact.', required=True)
        ],
        request_body=UnitIdsRequestSerializer,
        responses={
            200: ContactSerializer,
            400: openapi.Response('Invalid unit IDs', examples={'application/json': {'message': 'One or more unit IDs are invalid'}}),
            401: openapi.Response('Unauthorized'),
            403: openapi.Response('Permission denied'),
            404: openapi.Response('Not found'),
        }
    )


def clear_units():
    return swagger_auto_schema(
        operation_summary='Clear all units from a contact',
        operation_description='Removes all associated units. Only accessible to admin users.',
        tags=['admin.accounts.contacts'],
        manual_parameters=[
            openapi.Parameter('slug', openapi.IN_PATH, type=openapi.TYPE_STRING, description='Slug of the contact.', required=True)
        ],
        responses={
            200: ContactSerializer,
            401: openapi.Response('Unauthorized'),
            403: openapi.Response('Permission denied'),
            404: openapi.Response('Not found'),
        }
    )


def add_unit():
    return swagger_auto_schema(
        operation_summary='Add a single unit to contact',
        operation_description='Convenience endpoint to add one unit. Only accessible to admin users.',
        tags=['admin.accounts.contacts'],
        manual_parameters=[
            openapi.Parameter('slug', openapi.IN_PATH, type=openapi.TYPE_STRING, description='Slug of the contact.', required=True)
        ],
        request_body=SingleUnitRequestSerializer,
        responses={
            200: ContactSerializer,
            400: openapi.Response('Invalid unit_id'),
            401: openapi.Response('Unauthorized'),
            403: openapi.Response('Permission denied'),
            404: openapi.Response('Unit not found'),
        }
    )


def remove_unit():
    return swagger_auto_schema(
        operation_summary='Remove a single unit from contact',
        operation_description='Convenience endpoint to remove one unit. Only accessible to admin users.',
        tags=['admin.accounts.contacts'],
        manual_parameters=[
            openapi.Parameter('slug', openapi.IN_PATH, type=openapi.TYPE_STRING, description='Slug of the contact.', required=True)
        ],
        request_body=SingleUnitRequestSerializer,
        responses={
            200: ContactSerializer,
            400: openapi.Response('Invalid unit_id'),
            401: openapi.Response('Unauthorized'),
            403: openapi.Response('Permission denied'),
            404: openapi.Response('Unit not found'),
        }
    )


# =============================================================================
# Regular User View Decorators
# =============================================================================

def user_create():
    return swagger_auto_schema(
        operation_summary='Create a new contact',
        operation_description='Creates a new contact with a unique name and optional unit associations. Accessible to authenticated users.',
        tags=['accounts.contacts'],
        request_body=ContactSerializer,
        responses={
            201: ContactSerializer,
            400: openapi.Response('Invalid input data', examples={'application/json': {'detail': 'Invalid data'}}),
            401: openapi.Response('Unauthorized', examples={'application/json': {'detail': 'Authentication credentials were not provided.'}}),
        }
    )


def user_retrieve():
    return swagger_auto_schema(
        operation_summary='Retrieve a contact',
        operation_description='Retrieves details of a specific contact by its slug. Accessible to authenticated users.',
        tags=['accounts.contacts'],
        manual_parameters=[
            openapi.Parameter('slug', openapi.IN_PATH, type=openapi.TYPE_STRING, description='Slug of the contact to retrieve.', required=True)
        ],
        responses={
            200: ContactSerializer,
            401: openapi.Response('Unauthorized', examples={'application/json': {'detail': 'Authentication credentials were not provided.'}}),
            404: openapi.Response('Not found', examples={'application/json': {'detail': 'Not found.'}}),
        }
    )


def user_list():
    return swagger_auto_schema(
        operation_summary='List all contacts',
        operation_description='Retrieves a list of all contacts with optional filtering and searching by name or units. Accessible to authenticated users.',
        tags=['accounts.contacts'],
        manual_parameters=[
            openapi.Parameter('search', openapi.IN_QUERY, type=openapi.TYPE_STRING, description='Search contacts by name.'),
            openapi.Parameter('name', openapi.IN_QUERY, type=openapi.TYPE_STRING, description='Filter contacts by exact name.'),
            openapi.Parameter('units', openapi.IN_QUERY, type=openapi.TYPE_STRING, description='Filter contacts by unit IDs (comma-separated).'),
        ],
        responses={
            200: ContactSerializer(many=True),
            401: openapi.Response('Unauthorized', examples={'application/json': {'detail': 'Authentication credentials were not provided.'}}),
        }
    )