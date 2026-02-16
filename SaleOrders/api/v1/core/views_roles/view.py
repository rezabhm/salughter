# apps/core/views.py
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
    A comprehensive ViewSet for managing ViewsRoles (view-level role-based permissions).

    Provides full CRUD operations:
    - POST   → Create a new view-role mapping
    - GET    → List all mappings
    - GET /{id} → Retrieve a specific mapping
    - PATCH/PUT /{id} → Update a mapping
    - DELETE /{id} → Delete a mapping

    Secured with:
    - Custom JWT authentication
    - Fine-grained RoleBasedPermission checks
    """

    # Authentication & Permissions
    authentication_classes: list[BaseAuthentication] = [CustomJWTAuthentication]
    permission_classes: list[BasePermission] = [RoleBasedPermission]

    # Serializer & QuerySet
    serializer_class = ViewsRolesSerializer
    queryset = ViewsRoles.objects.all()
