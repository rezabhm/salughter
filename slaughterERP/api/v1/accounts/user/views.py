# api/v1/accounts/user/views.py
"""
User API ViewSets.
Two separate ViewSets:
- UserAdminAPIView: Full CRUD + all role management actions (IsAdminUser)
- UserAPIView: Limited to own profile retrieve/update (IsAuthenticated + ownership check)
"""

from django.utils.decorators import method_decorator
from rest_framework import viewsets, mixins
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework_simplejwt.authentication import JWTAuthentication
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters

from apps.accounts.models import CustomUser
from apps.accounts.serializers import CustomUserSerializer
from .conf import http_ok, http_created, http_not_found, http_no_content, http_forbidden
from .utils import (
    perform_add_roles,
    perform_remove_roles,
    perform_replace_roles,
    perform_clear_roles,
    perform_add_role,
    perform_remove_role,
)
from .swagger_decorator import (
    # Admin
    admin_list_decorator, admin_retrieve_decorator, admin_create_decorator,
    admin_update_decorator, admin_partial_update_decorator, admin_destroy_decorator,
    admin_add_roles_decorator, admin_remove_roles_decorator,
    admin_replace_roles_decorator, admin_clear_roles_decorator,
    admin_add_role_decorator, admin_remove_role_decorator,
    # User
    user_retrieve_decorator, user_update_decorator, user_partial_update_decorator,
)
from .constants import (
    ACTION_ADD_ROLES, ACTION_REMOVE_ROLES, ACTION_REPLACE_ROLES,
    ACTION_CLEAR_ROLES, ACTION_ADD_ROLE, ACTION_REMOVE_ROLE,
)


class UserAdminAPIView(
    viewsets.GenericViewSet,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
):
    """
    Admin-only ViewSet for full CustomUser management.
    Includes CRUD and comprehensive role management actions.
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = CustomUserSerializer
    queryset = CustomUser.objects.prefetch_related('roles').order_by('username')
    lookup_field = 'username'
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    filterset_fields = ['username', 'email', 'roles']
    search_fields = ['username', 'first_name', 'last_name', 'email']

    @method_decorator(admin_list_decorator())
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @method_decorator(admin_retrieve_decorator())
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @method_decorator(admin_create_decorator())
    def create(self, request, *args, **kwargs):
        response = super().create(request, *args, **kwargs)
        return http_created(response.data)

    @method_decorator(admin_update_decorator())
    def update(self, request, *args, **kwargs):
        response = super().update(request, *args, **kwargs)
        return http_ok(response.data)

    @method_decorator(admin_partial_update_decorator())
    def partial_update(self, request, *args, **kwargs):
        response = super().partial_update(request, *args, **kwargs)
        return http_ok(response.data)

    @method_decorator(admin_destroy_decorator())
    def destroy(self, request, *args, **kwargs):
        super().destroy(request, *args, **kwargs)
        return http_no_content()

    # Role Management Actions
    @method_decorator(admin_add_roles_decorator())
    @action(detail=True, methods=['post'], url_path=ACTION_ADD_ROLES)
    def add_roles(self, request, username=None):
        instance = self.get_object()
        result = perform_add_roles(instance, request.data)
        if result.status_code != 200:
            return result
        serializer = self.get_serializer(instance)
        return http_ok(serializer.data)

    @method_decorator(admin_remove_roles_decorator())
    @action(detail=True, methods=['post'], url_path=ACTION_REMOVE_ROLES)
    def remove_roles(self, request, username=None):
        instance = self.get_object()
        result = perform_remove_roles(instance, request.data)
        if result.status_code != 200:
            return result
        serializer = self.get_serializer(instance)
        return http_ok(serializer.data)

    @method_decorator(admin_replace_roles_decorator())
    @action(detail=True, methods=['put'], url_path=ACTION_REPLACE_ROLES)
    def replace_roles(self, request, username=None):
        instance = self.get_object()
        result = perform_replace_roles(instance, request.data)
        if result.status_code != 200:
            return result
        serializer = self.get_serializer(instance)
        return http_ok(serializer.data)

    @method_decorator(admin_clear_roles_decorator())
    @action(detail=True, methods=['post'], url_path=ACTION_CLEAR_ROLES)
    def clear_roles(self, request, username=None):
        instance = self.get_object()
        result = perform_clear_roles(instance)
        serializer = self.get_serializer(instance)
        return http_ok(serializer.data)

    @method_decorator(admin_add_role_decorator())
    @action(detail=True, methods=['post'], url_path=ACTION_ADD_ROLE)
    def add_role(self, request, username=None):
        instance = self.get_object()
        result = perform_add_role(instance, request.data)
        if result.status_code != 200:
            return result
        serializer = self.get_serializer(instance)
        return http_ok(serializer.data)

    @method_decorator(admin_remove_role_decorator())
    @action(detail=True, methods=['post'], url_path=ACTION_REMOVE_ROLE)
    def remove_role(self, request, username=None):
        instance = self.get_object()
        result = perform_remove_role(instance, request.data)
        if result.status_code != 200:
            return result
        serializer = self.get_serializer(instance)
        return http_ok(serializer.data)


class UserAPIView(
    viewsets.GenericViewSet,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
):
    """
    ViewSet for authenticated users to manage their own profile only.
    Enforces strict ownership check via username comparison.
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = CustomUserSerializer
    queryset = CustomUser.objects.prefetch_related('roles')
    lookup_field = 'username'

    def get_object(self):
        """Override to enforce ownership check."""
        obj = super().get_object()
        if obj.username != self.request.user.username:
            raise http_forbidden("You can only access your own profile.")
        return obj

    @method_decorator(user_retrieve_decorator())
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @method_decorator(user_update_decorator())
    def update(self, request, *args, **kwargs):
        response = super().update(request, *args, **kwargs)
        return http_ok(response.data)

    @method_decorator(user_partial_update_decorator())
    def partial_update(self, request, *args, **kwargs):
        response = super().partial_update(request, *args, **kwargs)
        return http_ok(response.data)