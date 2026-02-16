# api/v1/core/product_owner/views.py
"""
ProductOwner API ViewSets.
Two separate ViewSets:
- ProductOwnerAdminAPIView: Full CRUD + custom actions (IsAdminUser)
- ProductOwnerAPIView: list, retrieve, create + change_contact (IsAuthenticated)
"""

from django.utils.decorators import method_decorator
from rest_framework import viewsets, mixins
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework_simplejwt.authentication import JWTAuthentication
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters

from apps.core.models.ownership import ProductOwner
from apps.core.serializers import ProductOwnerSerializer
from .conf import http_ok, http_created, http_no_content
from .utils import perform_change_contact
from .swagger_decorator import (
    # Admin
    admin_list_decorator, admin_retrieve_decorator, admin_create_decorator,
    admin_update_decorator, admin_partial_update_decorator, admin_destroy_decorator,
    admin_change_contact_decorator,
    # User
    user_list_decorator, user_retrieve_decorator, user_create_decorator,
    user_change_contact_decorator,
)
from .constants import ACTION_CHANGE_CONTACT


class ProductOwnerAdminAPIView(
    viewsets.GenericViewSet,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
):
    """
    Admin-only ViewSet for full ProductOwner management.
    Includes full CRUD and contact change action.
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = ProductOwnerSerializer
    queryset = ProductOwner.objects.select_related('contact').order_by('contact__name')
    lookup_field = 'slug'
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    filterset_fields = ['contact']
    search_fields = ['contact__name']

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

    @method_decorator(admin_change_contact_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_CHANGE_CONTACT)
    def change_contact(self, request, slug=None):
        instance = self.get_object()
        result = perform_change_contact(instance, request.data)
        if result.status_code != 200:
            return result
        serializer = self.get_serializer(instance)
        return http_ok(serializer.data)


class ProductOwnerAPIView(
    viewsets.GenericViewSet,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
):
    """
    ViewSet for authenticated users.
    Allows listing, retrieving, creating, and changing contact association.
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = ProductOwnerSerializer
    queryset = ProductOwner.objects.select_related('contact').order_by('contact__name')
    lookup_field = 'slug'
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    filterset_fields = ['contact']
    search_fields = ['contact__name']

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

    @method_decorator(user_change_contact_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_CHANGE_CONTACT)
    def change_contact(self, request, slug=None):
        instance = self.get_object()
        result = perform_change_contact(instance, request.data)
        if result.status_code != 200:
            return result
        serializer = self.get_serializer(instance)
        return http_ok(serializer.data)