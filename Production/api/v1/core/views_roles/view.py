# apps/core/views.py
"""
API endpoints for core utility models.

This module provides secure, role-based management of:
- Global counters (Core)
- View-level role permissions (ViewsRoles)

All endpoints are protected by custom JWT authentication and fine-grained
RoleBasedPermission checks.
"""

from rest_framework import mixins, viewsets
from rest_framework.authentication import BaseAuthentication
from rest_framework.permissions import BasePermission


from apps.core.models import ViewsRoles
from apps.core.serializer import ViewsRolesSerializer
from utils.CustomJWTAuthentication.jwt_validator import CustomJWTAuthentication
from utils.permissions import RoleBasedPermission


class ViewsRolesViewSet(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    viewsets.GenericViewSet,
):
    """
    Comprehensive ViewSet for managing view-level role-based permissions.

    Supports full CRUD operations with bulk capabilities:
    - POST / → Create new permission mapping
    - GET / → List all mappings
    - GET /{id}/ → Retrieve specific mapping
    - PATCH /{id}/ → Partial update
    - DELETE /{id}/ → Delete mapping

    Secured with:
    - Custom JWT authentication
    - Role-based access control via RoleBasedPermission
    """

    # Security
    authentication_classes: list[BaseAuthentication] = [CustomJWTAuthentication]
    permission_classes: list[BasePermission] = [RoleBasedPermission]

    # Core configuration
    serializer_class = ViewsRolesSerializer
    queryset = ViewsRoles.objects.all()
