# api/v1/accounts/contact/view.py
"""
Contact API ViewSets with strict role separation and detailed Swagger documentation.
"""

from django.utils.decorators import method_decorator
from rest_framework import mixins, filters
from rest_framework.decorators import action
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.viewsets import GenericViewSet
from rest_framework_simplejwt.authentication import JWTAuthentication
from django_filters.rest_framework import DjangoFilterBackend

from apps.accounts.models import Contact
from apps.accounts.serializers import ContactSerializer
from utils.rest_framework_class import BaseAPIView

from .swagger_decorator import (
    admin_create, admin_retrieve, admin_update, admin_partial_update, admin_destroy, admin_list,
    change_name, add_units, remove_units, replace_units, clear_units, add_unit, remove_unit,
    user_create, user_retrieve, user_list
)
from .utils import (
    perform_change_name, perform_add_units, perform_remove_units,
    perform_replace_units, perform_clear_units, perform_add_unit, perform_remove_unit
)


@method_decorator(admin_list(), name='list')
@method_decorator(admin_retrieve(), name='retrieve')
@method_decorator(admin_create(), name='create')
@method_decorator(admin_update(), name='update')
@method_decorator(admin_partial_update(), name='partial_update')
@method_decorator(admin_destroy(), name='destroy')
class ContactAdminAPIView(
    BaseAPIView,
    GenericViewSet,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
):
    """
    Full contact management API for administrators.
    Supports complete CRUD and advanced unit operations.
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = ContactSerializer
    lookup_field = 'slug'
    queryset = Contact.objects.all()
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    filterset_fields = ['name', 'units']
    search_fields = ['name']

    def get_queryset(self):
        return super().get_queryset().prefetch_related('units')

    @action(detail=True, methods=['post'])
    @method_decorator(change_name())
    def change_name(self, request, slug=None):
        contact = self.get_object()
        return perform_change_name(contact, request.data)

    @action(detail=True, methods=['post'])
    @method_decorator(add_units())
    def add_units(self, request, slug=None):
        contact = self.get_object()
        return perform_add_units(contact, request.data)

    @action(detail=True, methods=['post'])
    @method_decorator(remove_units())
    def remove_units(self, request, slug=None):
        contact = self.get_object()
        return perform_remove_units(contact, request.data)

    @action(detail=True, methods=['post'])
    @method_decorator(replace_units())
    def replace_units(self, request, slug=None):
        contact = self.get_object()
        return perform_replace_units(contact, request.data)

    @action(detail=True, methods=['post'])
    @method_decorator(clear_units())
    def clear_units(self, request, slug=None):
        contact = self.get_object()
        return perform_clear_units(contact)

    @action(detail=True, methods=['post'])
    @method_decorator(add_unit())
    def add_unit(self, request, slug=None):
        contact = self.get_object()
        return perform_add_unit(contact, request.data)

    @action(detail=True, methods=['post'])
    @method_decorator(remove_unit())
    def remove_unit(self, request, slug=None):
        contact = self.get_object()
        return perform_remove_unit(contact, request.data)


@method_decorator(user_list(), name='list')
@method_decorator(user_retrieve(), name='retrieve')
@method_decorator(user_create(), name='create')
class ContactAPIView(
    BaseAPIView,
    GenericViewSet,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
):
    """
    Limited contact API for authenticated regular users.
    Allows creating, viewing, and listing contacts.
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = ContactSerializer
    lookup_field = 'slug'
    queryset = Contact.objects.all()
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    filterset_fields = ['name', 'units']
    search_fields = ['name']

    def get_queryset(self):
        return super().get_queryset().prefetch_related('units')