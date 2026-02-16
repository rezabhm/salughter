# apps/core/views.py
"""
API endpoints for managing core utility models.

This module provides secure, role-based management of view-level permissions
(ViewsRoles). All operations are protected by custom JWT authentication
and fine-grained RoleBasedPermission.

Supports full CRUD with bulk capabilities for efficient permission management.
"""

from typing import List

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

    Provides full CRUD operations with bulk support:

    - **GET /** → List all permission mappings
    - **GET /{id}/** → Retrieve specific mapping
    - **POST /** → Create new permission mapping
    - **PATCH /{id}/** → Partial update
    - **DELETE /{id}/** → Delete mapping

    Additional custom actions:
    - **POST /bulk_create/** → Bulk create multiple mappings
    - **PATCH /bulk_update/** → Bulk partial update (future expansion)

    Secured with:
    - Custom JWT authentication
    - RoleBasedPermission (fine-grained per-view+method control)
    """

    # Security
    authentication_classes: List[BaseAuthentication] = [CustomJWTAuthentication]
    permission_classes: List[BasePermission] = [RoleBasedPermission]

    # Core configuration
    serializer_class = ViewsRolesSerializer
    queryset = ViewsRoles.objects.all().order_by("view_name", "method")
