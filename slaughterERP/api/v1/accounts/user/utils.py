# api/v1/accounts/user/utils.py
"""
Business logic and validation for CustomUser custom actions.
All validation, transactions, and error handling are centralized here.
"""

from django.db import transaction
from django.core.exceptions import ObjectDoesNotExist
from django.utils.translation import gettext_lazy as _

from apps.accounts.models import Role
from .conf import http_ok, http_bad_request, http_not_found
from .swagger import (
    AddRolesRequestSerializer,
    RemoveRolesRequestSerializer,
    ReplaceRolesRequestSerializer,
    SingleRoleRequestSerializer,
)


def perform_add_roles(instance, validated_data: dict):
    """Add multiple roles to the user."""
    serializer = AddRolesRequestSerializer(data=validated_data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)

    role_ids = serializer.validated_data['role_ids']
    try:
        roles = Role.objects.filter(id__in=role_ids)
        missing = set(role_ids) - set(roles.values_list('id', flat=True))
        if missing:
            return http_bad_request({"role_ids": [f"Roles with IDs {list(missing)} do not exist."]})
        instance.roles.add(*roles)
    except Exception:
        return http_bad_request({"role_ids": ["Invalid role IDs provided."]})

    return http_ok(message="Roles added successfully.")


def perform_remove_roles(instance, validated_data: dict):
    """Remove multiple roles from the user."""
    serializer = RemoveRolesRequestSerializer(data=validated_data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)

    role_ids = serializer.validated_data['role_ids']
    removed_count = instance.roles.filter(id__in=role_ids).delete()[0]
    if removed_count == 0:
        return http_bad_request({"role_ids": ["None of the provided roles were associated with this user."]})

    return http_ok(message="Roles removed successfully.")


def perform_replace_roles(instance, validated_data: dict):
    """Replace all current roles with a new set."""
    serializer = ReplaceRolesRequestSerializer(data=validated_data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)

    role_ids = serializer.validated_data['role_ids']
    try:
        roles = Role.objects.filter(id__in=role_ids)
        missing = set(role_ids) - set(roles.values_list('id', flat=True))
        if missing:
            return http_bad_request({"role_ids": [f"Roles with IDs {list(missing)} do not exist."]})
        with transaction.atomic():
            instance.roles.clear()
            instance.roles.add(*roles)
    except Exception:
        return http_bad_request({"role_ids": ["Invalid role IDs provided."]})

    return http_ok(message="Roles replaced successfully.")


def perform_clear_roles(instance, validated_data: dict = None):
    """Remove all roles from the user."""
    instance.roles.clear()
    return http_ok(message="All roles cleared successfully.")


def perform_add_role(instance, validated_data: dict):
    """Add a single role."""
    serializer = SingleRoleRequestSerializer(data=validated_data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)

    role_id = serializer.validated_data['role_id']
    try:
        role = Role.objects.get(id=role_id)
        instance.roles.add(role)
    except ObjectDoesNotExist:
        return http_bad_request({"role_id": ["Role does not exist."]})

    return http_ok(message="Role added successfully.")


def perform_remove_role(instance, validated_data: dict):
    """Remove a single role."""
    serializer = SingleRoleRequestSerializer(data=validated_data)
    if not serializer.is_valid():
        return http_bad_request(serializer.errors)

    role_id = serializer.validated_data['role_id']
    removed = instance.roles.filter(id=role_id).delete()
    if not removed[0]:
        return http_bad_request({"role_id": ["Role not associated with this user."]})

    return http_ok(message="Role removed successfully.")