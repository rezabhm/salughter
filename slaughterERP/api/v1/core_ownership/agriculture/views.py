# api/v1/core/agriculture/views.py
"""
Agriculture API ViewSets.
Two separate ViewSets:
- AgricultureAdminAPIView: Full CRUD + all custom actions (IsAdminUser)
- AgricultureAPIView: list, retrieve, create + custom actions (IsAuthenticated)
"""

from django.utils.decorators import method_decorator
from rest_framework import viewsets, mixins
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework_simplejwt.authentication import JWTAuthentication
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters

from apps.core.models.ownership import Agriculture
from apps.core.serializers import AgricultureSerializer
from .conf import http_ok, http_created, http_not_found, http_no_content
from .utils import perform_change_name, perform_change_city
from .swagger_decorator import (
    # Admin
    admin_list_decorator, admin_retrieve_decorator, admin_create_decorator,
    admin_update_decorator, admin_partial_update_decorator, admin_destroy_decorator,
    admin_change_name_decorator, admin_change_city_decorator,
    # User
    user_list_decorator, user_retrieve_decorator, user_create_decorator,
    user_change_name_decorator, user_change_city_decorator,
)
from .constants import ACTION_CHANGE_NAME, ACTION_CHANGE_CITY


class AgricultureAdminAPIView(
    viewsets.GenericViewSet,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
):
    """
    Admin-only ViewSet for full Agriculture management.
    Includes full CRUD and granular custom actions.
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = AgricultureSerializer
    queryset = Agriculture.objects.select_related('city').order_by('name')
    lookup_field = 'slug'
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    filterset_fields = ['name', 'city']
    search_fields = ['name', 'city__name']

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

    @method_decorator(admin_change_name_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_CHANGE_NAME)
    def change_name(self, request, slug=None):
        instance = self.get_object()
        result = perform_change_name(instance, request.data)
        if result.status_code != 200:
            return result
        serializer = self.get_serializer(instance)
        return http_ok(serializer.data)

    @method_decorator(admin_change_city_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_CHANGE_CITY)
    def change_city(self, request, slug=None):
        instance = self.get_object()
        result = perform_change_city(instance, request.data)
        if result.status_code != 200:
            return result
        serializer = self.get_serializer(instance)
        return http_ok(serializer.data)


class AgricultureAPIView(
    viewsets.GenericViewSet,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
):
    """
    ViewSet for authenticated users.
    Allows listing, retrieving, creating, and limited modifications (name & city change).
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = AgricultureSerializer
    queryset = Agriculture.objects.select_related('city').order_by('name')
    lookup_field = 'slug'
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    filterset_fields = ['name', 'city']
    search_fields = ['name', 'city__name']

    @method_decorator(user_list_decorator())
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @method_decorator(user_retrieve_decorator())
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @method_decorator(user_create_decorator())
    def create(self, request, *args, **kwargs):
        response = super().create(request, *args, **kwargs)
        return http_created(response.data)

    @method_decorator(user_change_name_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_CHANGE_NAME)
    def change_name(self, request, slug=None):
        instance = self.get_object()
        result = perform_change_name(instance, request.data)
        if result.status_code != 200:
            return result
        serializer = self.get_serializer(instance)
        return http_ok(serializer.data)

    @method_decorator(user_change_city_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_CHANGE_CITY)
    def change_city(self, request, slug=None):
        instance = self.get_object()
        result = perform_change_city(instance, request.data)
        if result.status_code != 200:
            return result
        serializer = self.get_serializer(instance)
        return http_ok(serializer.data)