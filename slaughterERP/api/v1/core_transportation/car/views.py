# api/v1/core/car/views.py
"""
Complete Car ViewSets with all custom actions.
All actions are available to both Admin (full CRUD) and Authenticated users (list/retrieve/create + all actions).
"""

from django.utils.decorators import method_decorator
from rest_framework import viewsets, mixins
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework_simplejwt.authentication import JWTAuthentication
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters

from apps.core.models.transportation import Car
from apps.core.serializers import CarSerializer
from .conf import http_ok, http_created, http_no_content
from .utils import (
    perform_change_prefix_number, perform_change_alphabet, perform_change_postfix_number,
    perform_change_city, perform_toggle_has_refrigerator, perform_set_has_refrigerator,
    perform_change_product_category, perform_toggle_repetitive, perform_set_repetitive,
    perform_change_driver, perform_remove_driver, perform_change_plate, perform_change_all_basic,
)
from .swagger_decorator import (
    admin_list_decorator, admin_retrieve_decorator, admin_create_decorator,
    admin_update_decorator, admin_partial_update_decorator, admin_destroy_decorator,
    admin_change_prefix_number_decorator, admin_change_alphabet_decorator,
    admin_change_postfix_number_decorator, admin_change_city_decorator,
    admin_toggle_has_refrigerator_decorator, admin_set_has_refrigerator_decorator,
    admin_change_product_category_decorator, admin_toggle_repetitive_decorator,
    admin_set_repetitive_decorator, admin_change_driver_decorator, admin_remove_driver_decorator,
    admin_change_plate_decorator, admin_change_all_basic_decorator,
    user_list_decorator, user_retrieve_decorator, user_create_decorator,
    user_change_prefix_number_decorator, user_change_alphabet_decorator,
    user_change_postfix_number_decorator, user_change_city_decorator,
    user_toggle_has_refrigerator_decorator, user_set_has_refrigerator_decorator,
    user_change_product_category_decorator, user_toggle_repetitive_decorator,
    user_set_repetitive_decorator, user_change_driver_decorator, user_remove_driver_decorator,
    user_change_plate_decorator, user_change_all_basic_decorator,
)
from .constants import (
    ACTION_CHANGE_PREFIX_NUMBER, ACTION_CHANGE_ALPHABET, ACTION_CHANGE_POSTFIX_NUMBER,
    ACTION_CHANGE_CITY, ACTION_TOGGLE_HAS_REFRIGERATOR, ACTION_SET_HAS_REFRIGERATOR,
    ACTION_CHANGE_PRODUCT_CATEGORY, ACTION_TOGGLE_REPETITIVE, ACTION_SET_REPETITIVE,
    ACTION_CHANGE_DRIVER, ACTION_REMOVE_DRIVER, ACTION_CHANGE_PLATE, ACTION_CHANGE_ALL_BASIC,
)


class CarAdminAPIView(
    viewsets.GenericViewSet,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
):
    """
    Admin-only ViewSet for full Car management.
    Includes full CRUD + all granular custom actions.
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAdminUser]
    serializer_class = CarSerializer
    queryset = Car.objects.select_related('city_code', 'product_category', 'driver').order_by('prefix_number', 'alphabet', 'postfix_number')
    lookup_field = 'slug'
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    filterset_fields = ['city_code', 'product_category', 'driver']
    search_fields = ['slug', 'city_code__name', 'product_category__name', 'driver__contact__name']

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

    # Granular actions
    @method_decorator(admin_change_prefix_number_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_CHANGE_PREFIX_NUMBER)
    def change_prefix_number(self, request, slug=None):
        instance = self.get_object()
        result = perform_change_prefix_number(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(admin_change_alphabet_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_CHANGE_ALPHABET)
    def change_alphabet(self, request, slug=None):
        instance = self.get_object()
        result = perform_change_alphabet(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(admin_change_postfix_number_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_CHANGE_POSTFIX_NUMBER)
    def change_postfix_number(self, request, slug=None):
        instance = self.get_object()
        result = perform_change_postfix_number(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(admin_change_city_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_CHANGE_CITY)
    def change_city(self, request, slug=None):
        instance = self.get_object()
        result = perform_change_city(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(admin_toggle_has_refrigerator_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_TOGGLE_HAS_REFRIGERATOR)
    def toggle_has_refrigerator(self, request, slug=None):
        instance = self.get_object()
        result = perform_toggle_has_refrigerator(instance)
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(admin_set_has_refrigerator_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_SET_HAS_REFRIGERATOR)
    def set_has_refrigerator(self, request, slug=None):
        instance = self.get_object()
        result = perform_set_has_refrigerator(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(admin_change_product_category_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_CHANGE_PRODUCT_CATEGORY)
    def change_product_category(self, request, slug=None):
        instance = self.get_object()
        result = perform_change_product_category(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(admin_toggle_repetitive_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_TOGGLE_REPETITIVE)
    def toggle_repetitive(self, request, slug=None):
        instance = self.get_object()
        result = perform_toggle_repetitive(instance)
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(admin_set_repetitive_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_SET_REPETITIVE)
    def set_repetitive(self, request, slug=None):
        instance = self.get_object()
        result = perform_set_repetitive(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(admin_change_driver_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_CHANGE_DRIVER)
    def change_driver(self, request, slug=None):
        instance = self.get_object()
        result = perform_change_driver(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(admin_remove_driver_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_REMOVE_DRIVER)
    def remove_driver(self, request, slug=None):
        instance = self.get_object()
        result = perform_remove_driver(instance)
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(admin_change_plate_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_CHANGE_PLATE)
    def change_plate(self, request, slug=None):
        instance = self.get_object()
        result = perform_change_plate(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(admin_change_all_basic_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_CHANGE_ALL_BASIC)
    def change_all_basic(self, request, slug=None):
        instance = self.get_object()
        result = perform_change_all_basic(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)


class CarAPIView(
    viewsets.GenericViewSet,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
):
    """
    ViewSet for authenticated users.
    Allows list, retrieve, create + all granular custom actions.
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = CarSerializer
    queryset = Car.objects.select_related('city_code', 'product_category', 'driver').order_by('prefix_number', 'alphabet', 'postfix_number')
    lookup_field = 'slug'
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    filterset_fields = ['city_code', 'product_category', 'driver']
    search_fields = ['slug', 'city_code__name', 'product_category__name', 'driver__contact__name']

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

    # All granular actions for regular users
    @method_decorator(user_change_prefix_number_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_CHANGE_PREFIX_NUMBER)
    def change_prefix_number(self, request, slug=None):
        instance = self.get_object()
        result = perform_change_prefix_number(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(user_change_alphabet_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_CHANGE_ALPHABET)
    def change_alphabet(self, request, slug=None):
        instance = self.get_object()
        result = perform_change_alphabet(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(user_change_postfix_number_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_CHANGE_POSTFIX_NUMBER)
    def change_postfix_number(self, request, slug=None):
        instance = self.get_object()
        result = perform_change_postfix_number(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(user_change_city_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_CHANGE_CITY)
    def change_city(self, request, slug=None):
        instance = self.get_object()
        result = perform_change_city(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(user_toggle_has_refrigerator_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_TOGGLE_HAS_REFRIGERATOR)
    def toggle_has_refrigerator(self, request, slug=None):
        instance = self.get_object()
        result = perform_toggle_has_refrigerator(instance)
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(user_set_has_refrigerator_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_SET_HAS_REFRIGERATOR)
    def set_has_refrigerator(self, request, slug=None):
        instance = self.get_object()
        result = perform_set_has_refrigerator(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(user_change_product_category_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_CHANGE_PRODUCT_CATEGORY)
    def change_product_category(self, request, slug=None):
        instance = self.get_object()
        result = perform_change_product_category(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(user_toggle_repetitive_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_TOGGLE_REPETITIVE)
    def toggle_repetitive(self, request, slug=None):
        instance = self.get_object()
        result = perform_toggle_repetitive(instance)
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(user_set_repetitive_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_SET_REPETITIVE)
    def set_repetitive(self, request, slug=None):
        instance = self.get_object()
        result = perform_set_repetitive(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(user_change_driver_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_CHANGE_DRIVER)
    def change_driver(self, request, slug=None):
        instance = self.get_object()
        result = perform_change_driver(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(user_remove_driver_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_REMOVE_DRIVER)
    def remove_driver(self, request, slug=None):
        instance = self.get_object()
        result = perform_remove_driver(instance)
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(user_change_plate_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_CHANGE_PLATE)
    def change_plate(self, request, slug=None):
        instance = self.get_object()
        result = perform_change_plate(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)

    @method_decorator(user_change_all_basic_decorator())
    @action(detail=True, methods=['patch'], url_path=ACTION_CHANGE_ALL_BASIC)
    def change_all_basic(self, request, slug=None):
        instance = self.get_object()
        result = perform_change_all_basic(instance, request.data)
        if result.status_code != 200:
            return result
        return http_ok(self.get_serializer(instance).data)