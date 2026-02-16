# api/v1/core/driver/views.py
"""
Driver API ViewSets.
Two separate ViewSets:
- DriverAdminAPIView: Full CRUD + all contact management actions (IsAdminUser)
- DriverAPIView: list, retrieve, create + contact management actions (IsAuthenticated)
"""

from django.utils.decorators import method_decorator
from rest_framework import viewsets, mixins
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework_simplejwt.authentication import JWTAuthentication
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters

from apps.core.models.transportation import Driver
from apps.core.serializers import DriverSerializer
from .conf import http_ok, http_created, http_no_content
from .utils import (
    perform_add_contacts,
    perform_remove_contacts,
    perform_replace_contacts,
    perform_clear_contacts,
    perform_add_contact,
    perform_remove_contact,
)
from .swagger_decorator import (
    # Admin
    admin_list_decorator, admin_retrieve_decorator, admin_create_decorator,
    admin_update_decorator, admin_partial_update_decorator, admin_destroy_decorator,
    admin_add_contacts_decorator, admin_remove_contacts_decorator,
    admin_replace_contacts_decorator, admin_clear_contacts_decorator,
    admin_add_contact_decorator, admin_remove_contact_decorator,
    # User
    user_list_decorator, user_retrieve_decorator, user_create_decorator,
    user_add_contacts_decorator, user_remove_contacts_decorator,
    user_replace_contacts_decorator, user_clear_contacts_decorator,
    user_add_contact_decorator, user_remove_contact_decorator,
)
from .constants import (
    ACTION_ADD_CONTACTS, ACTION_REMOVE_CONTACTS, ACTION_REPLACE_CONTACTS,
    ACTION_CLEAR_CONTACTS, ACTION_ADD_CONTACT, ACTION_REMOVE_CONTACT,
)


class DriverAdminAPIView(
    viewsets.GenericViewSet,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
):
    """
    Admin-only ViewSet for full Driver management.
    Includes full CRUD and comprehensive contact management actions.
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = DriverSerializer
    queryset = Driver.objects.select_related('contact').prefetch_related('contacts').order_by('contact__name')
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

    # Contact Management Actions
    @method_decorator(admin_add_contacts_decorator())
    @action(detail=True, methods=['post'], url_path=ACTION_ADD_CONTACTS)
    def add_contacts(self, request, slug=None):
        instance = self.get_object()
        result = perform_add_contacts(instance, request.data)
        if result.status_code != 200:
            return result
        serializer = self.get_serializer(instance)
        return http_ok(serializer.data)

    @method_decorator(admin_remove_contacts_decorator())
    @action(detail=True, methods=['post'], url_path=ACTION_REMOVE_CONTACTS)
    def remove_contacts(self, request, slug=None):
        instance = self.get_object()
        result = perform_remove_contacts(instance, request.data)
        if result.status_code != 200:
            return result
        serializer = self.get_serializer(instance)
        return http_ok(serializer.data)

    @method_decorator(admin_replace_contacts_decorator())
    @action(detail=True, methods=['put'], url_path=ACTION_REPLACE_CONTACTS)
    def replace_contacts(self, request, slug=None):
        instance = self.get_object()
        result = perform_replace_contacts(instance, request.data)
        if result.status_code != 200:
            return result
        serializer = self.get_serializer(instance)
        return http_ok(serializer.data)

    @method_decorator(admin_clear_contacts_decorator())
    @action(detail=True, methods=['post'], url_path=ACTION_CLEAR_CONTACTS)
    def clear_contacts(self, request, slug=None):
        instance = self.get_object()
        result = perform_clear_contacts(instance)
        serializer = self.get_serializer(instance)
        return http_ok(serializer.data)

    @method_decorator(admin_add_contact_decorator())
    @action(detail=True, methods=['post'], url_path=ACTION_ADD_CONTACT)
    def add_contact(self, request, slug=None):
        instance = self.get_object()
        result = perform_add_contact(instance, request.data)
        if result.status_code != 200:
            return result
        serializer = self.get_serializer(instance)
        return http_ok(serializer.data)

    @method_decorator(admin_remove_contact_decorator())
    @action(detail=True, methods=['post'], url_path=ACTION_REMOVE_CONTACT)
    def remove_contact(self, request, slug=None):
        instance = self.get_object()
        result = perform_remove_contact(instance, request.data)
        if result.status_code != 200:
            return result
        serializer = self.get_serializer(instance)
        return http_ok(serializer.data)


class DriverAPIView(
    viewsets.GenericViewSet,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
):
    """
    ViewSet for authenticated users.
    Allows listing, retrieving, creating, and full contact management actions.
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = DriverSerializer
    queryset = Driver.objects.select_related('contact').prefetch_related('contacts').order_by('contact__name')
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

    @method_decorator(user_add_contacts_decorator())
    @action(detail=True, methods=['post'], url_path=ACTION_ADD_CONTACTS)
    def add_contacts(self, request, slug=None):
        instance = self.get_object()
        result = perform_add_contacts(instance, request.data)
        if result.status_code != 200:
            return result
        serializer = self.get_serializer(instance)
        return http_ok(serializer.data)

    @method_decorator(user_remove_contacts_decorator())
    @action(detail=True, methods=['post'], url_path=ACTION_REMOVE_CONTACTS)
    def remove_contacts(self, request, slug=None):
        instance = self.get_object()
        result = perform_remove_contacts(instance, request.data)
        if result.status_code != 200:
            return result
        serializer = self.get_serializer(instance)
        return http_ok(serializer.data)

    @method_decorator(user_replace_contacts_decorator())
    @action(detail=True, methods=['put'], url_path=ACTION_REPLACE_CONTACTS)
    def replace_contacts(self, request, slug=None):
        instance = self.get_object()
        result = perform_replace_contacts(instance, request.data)
        if result.status_code != 200:
            return result
        serializer = self.get_serializer(instance)
        return http_ok(serializer.data)

    @method_decorator(user_clear_contacts_decorator())
    @action(detail=True, methods=['post'], url_path=ACTION_CLEAR_CONTACTS)
    def clear_contacts(self, request, slug=None):
        instance = self.get_object()
        result = perform_clear_contacts(instance)
        serializer = self.get_serializer(instance)
        return http_ok(serializer.data)

    @method_decorator(user_add_contact_decorator())
    @action(detail=True, methods=['post'], url_path=ACTION_ADD_CONTACT)
    def add_contact(self, request, slug=None):
        instance = self.get_object()
        result = perform_add_contact(instance, request.data)
        if result.status_code != 200:
            return result
        serializer = self.get_serializer(instance)
        return http_ok(serializer.data)

    @method_decorator(user_remove_contact_decorator())
    @action(detail=True, methods=['post'], url_path=ACTION_REMOVE_CONTACT)
    def remove_contact(self, request, slug=None):
        instance = self.get_object()
        result = perform_remove_contact(instance, request.data)
        if result.status_code != 200:
            return result
        serializer = self.get_serializer(instance)
        return http_ok(serializer.data)