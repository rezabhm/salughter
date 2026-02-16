# api/v1/product/product/views.py
"""
Product API ViewSets.
- ProductAdminAPIView: Full CRUD + all custom actions (IsAdminUser)
- ProductAPIView: list, retrieve + all custom actions (IsAuthenticated)
"""

from django.utils.decorators import method_decorator
from rest_framework import viewsets, mixins
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework_simplejwt.authentication import JWTAuthentication
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters

from apps.product.models import Product
from apps.product.serializers import ProductSerializer
from .conf import http_ok, http_created, http_no_content
from .utils import (
    perform_change_name, perform_change_code, perform_change_category,
    perform_add_units, perform_remove_units, perform_replace_units,
    perform_clear_units, perform_add_unit, perform_remove_unit,
)
from .swagger_decorator import (
    admin_list_decorator, admin_retrieve_decorator, admin_create_decorator,
    admin_update_decorator, admin_partial_update_decorator, admin_destroy_decorator,
    admin_change_name_decorator, admin_change_code_decorator, admin_change_category_decorator,
    admin_add_units_decorator, admin_remove_units_decorator, admin_replace_units_decorator,
    admin_clear_units_decorator, admin_add_unit_decorator, admin_remove_unit_decorator,
    user_list_decorator, user_retrieve_decorator,
    user_change_name_decorator, user_change_code_decorator, user_change_category_decorator,
    user_add_units_decorator, user_remove_units_decorator, user_replace_units_decorator,
    user_clear_units_decorator, user_add_unit_decorator, user_remove_unit_decorator,
)
from .constants import (
    ACTION_CHANGE_NAME, ACTION_CHANGE_CODE, ACTION_CHANGE_CATEGORY,
    ACTION_ADD_UNITS, ACTION_REMOVE_UNITS, ACTION_REPLACE_UNITS,
    ACTION_CLEAR_UNITS, ACTION_ADD_UNIT, ACTION_REMOVE_UNIT,
)


class ProductAdminAPIView(
    viewsets.GenericViewSet,
    mixins.CreateModelMixin, mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin, mixins.DestroyModelMixin, mixins.ListModelMixin,
):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = ProductSerializer
    queryset = Product.objects.select_related('category').prefetch_related('units').order_by('name')
    lookup_field = 'slug'
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    filterset_fields = ['name', 'code', 'category', 'units']
    search_fields = ['name', 'code', 'category__name', 'units__name']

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
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(admin_change_code_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_CHANGE_CODE)
    def change_code(self, request, slug=None):
        instance = self.get_object()
        result = perform_change_code(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(admin_change_category_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_CHANGE_CATEGORY)
    def change_category(self, request, slug=None):
        instance = self.get_object()
        result = perform_change_category(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(admin_add_units_decorator())
    @action(detail=True, methods=['post'], url_path=ACTION_ADD_UNITS)
    def add_units(self, request, slug=None):
        instance = self.get_object()
        result = perform_add_units(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(admin_remove_units_decorator())
    @action(detail=True, methods=['post'], url_path=ACTION_REMOVE_UNITS)
    def remove_units(self, request, slug=None):
        instance = self.get_object()
        result = perform_remove_units(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(admin_replace_units_decorator())
    @action(detail=True, methods=['put'], url_path=ACTION_REPLACE_UNITS)
    def replace_units(self, request, slug=None):
        instance = self.get_object()
        result = perform_replace_units(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(admin_clear_units_decorator())
    @action(detail=True, methods=['post'], url_path=ACTION_CLEAR_UNITS)
    def clear_units(self, request, slug=None):
        instance = self.get_object()
        result = perform_clear_units(instance)
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(admin_add_unit_decorator())
    @action(detail=True, methods=['post'], url_path=ACTION_ADD_UNIT)
    def add_unit(self, request, slug=None):
        instance = self.get_object()
        result = perform_add_unit(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(admin_remove_unit_decorator())
    @action(detail=True, methods=['post'], url_path=ACTION_REMOVE_UNIT)
    def remove_unit(self, request, slug=None):
        instance = self.get_object()
        result = perform_remove_unit(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)


class ProductAPIView(
    viewsets.GenericViewSet,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = ProductSerializer
    queryset = Product.objects.select_related('category').prefetch_related('units').order_by('name')
    lookup_field = 'slug'
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    filterset_fields = ['name', 'code', 'category', 'units']
    search_fields = ['name', 'code', 'category__name', 'units__name']

    @method_decorator(user_list_decorator())
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @method_decorator(user_retrieve_decorator())
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @method_decorator(user_change_name_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_CHANGE_NAME)
    def change_name(self, request, slug=None):
        instance = self.get_object()
        result = perform_change_name(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(user_change_code_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_CHANGE_CODE)
    def change_code(self, request, slug=None):
        instance = self.get_object()
        result = perform_change_code(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(user_change_category_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_CHANGE_CATEGORY)
    def change_category(self, request, slug=None):
        instance = self.get_object()
        result = perform_change_category(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(user_add_units_decorator())
    @action(detail=True, methods=['post'], url_path=ACTION_ADD_UNITS)
    def add_units(self, request, slug=None):
        instance = self.get_object()
        result = perform_add_units(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(user_remove_units_decorator())
    @action(detail=True, methods=['post'], url_path=ACTION_REMOVE_UNITS)
    def remove_units(self, request, slug=None):
        instance = self.get_object()
        result = perform_remove_units(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(user_replace_units_decorator())
    @action(detail=True, methods=['put'], url_path=ACTION_REPLACE_UNITS)
    def replace_units(self, request, slug=None):
        instance = self.get_object()
        result = perform_replace_units(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(user_clear_units_decorator())
    @action(detail=True, methods=['post'], url_path=ACTION_CLEAR_UNITS)
    def clear_units(self, request, slug=None):
        instance = self.get_object()
        result = perform_clear_units(instance)
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(user_add_unit_decorator())
    @action(detail=True, methods=['post'], url_path=ACTION_ADD_UNIT)
    def add_unit(self, request, slug=None):
        instance = self.get_object()
        result = perform_add_unit(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(user_remove_unit_decorator())
    @action(detail=True, methods=['post'], url_path=ACTION_REMOVE_UNIT)
    def remove_unit(self, request, slug=None):
        instance = self.get_object()
        result = perform_remove_unit(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)