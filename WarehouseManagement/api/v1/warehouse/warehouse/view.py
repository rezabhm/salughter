# api/v1/warehouse/warehouse/views.py
"""
API endpoint for managing Warehouse documents.

Provides full CRUD operations and management actions
for activation, naming, description, and type changes.
"""

from django.utils.decorators import method_decorator

from api.v1.warehouse.warehouse.swagger_decorator import (
    bulk_post_request_decorator,
    single_post_request_decorator,
    bulk_patch_request_decorator,
    single_patch_request_decorator,
    bulk_get_decorator,
    single_get_decorator,
    bulk_delete_request_decorator,
    single_delete_request_decorator,
    action_toggle_activation_decorator,
    action_change_name_decorator,
    action_change_description_decorator,
    action_change_type_decorator,
)
from api.v1.warehouse.warehouse.utils import action_handler

from apps.warehouse.documents import Warehouse
from apps.warehouse.serializer import WarehouseSerializer, WarehouseSerializerPOST
from utils.CustomAPIView.api_view import CustomAPIView


@method_decorator(name='bulk_post_request', decorator=bulk_post_request_decorator)
@method_decorator(name='single_post_request', decorator=single_post_request_decorator)
@method_decorator(name='bulk_patch_request', decorator=bulk_patch_request_decorator)
@method_decorator(name='single_patch_request', decorator=single_patch_request_decorator)
@method_decorator(name='bulk_get', decorator=bulk_get_decorator)
@method_decorator(name='single_get', decorator=single_get_decorator)
@method_decorator(name='bulk_delete_request', decorator=bulk_delete_request_decorator)
@method_decorator(name='single_delete_request', decorator=single_delete_request_decorator)
@method_decorator(name='action_toggle_activation', decorator=action_toggle_activation_decorator)
@method_decorator(name='action_change_name', decorator=action_change_name_decorator)
@method_decorator(name='action_change_description', decorator=action_change_description_decorator)
@method_decorator(name='action_change_type', decorator=action_change_type_decorator)
class WarehouseAPIView(CustomAPIView):
    """
    Comprehensive API for managing warehouses.

    Supports activation control and full configuration updates.
    """

    model = Warehouse
    lookup_field = 'id'
    ordering_fields = 'name'  # Alphabetical for easy lookup

    serializer_class = {
        'GET': WarehouseSerializer,
        'POST': WarehouseSerializerPOST,
        'PATCH': WarehouseSerializer,
        'PERFORM_ACTION': {}
    }

    allowed_roles = {
        'GET': ['admin', 'warehouse_manager', 'production_manager'],
        'POST': ['admin'],
        'PATCH': ['admin'],
        'DELETE': ['admin'],
        'PERFORM_ACTION': ['admin', 'warehouse_manager'],
    }

    elasticsearch_index_name = 'warehouse'
    elasticsearch_fields = [
        "name",
        "is_active",
        "is_production_warehouse",
        "description",
    ]

    def get_queryset(self):
        return Warehouse.objects().order_by(self.ordering_fields)

    def _perform_action(self, request, slug=None, action_type: str = ''):
        user = request.user_payload.get('username', 'unknown')
        return action_handler(
            user=user,
            slug_id=slug,
            lookup_field=self.lookup_field,
            action_type=action_type,
            validated_data=request.data,
        )

    def action_toggle_activation(self, request, slug=None):
        """Activate or deactivate the warehouse."""
        return self._perform_action(request, slug, 'toggle_activation')

    def action_change_name(self, request, slug=None):
        """Update warehouse name (unique)."""
        return self._perform_action(request, slug, 'change_name')

    def action_change_description(self, request, slug=None):
        """Update warehouse description."""
        return self._perform_action(request, slug, 'change_description')

    def action_change_type(self, request, slug=None):
        """Switch warehouse type (production/storage)."""
        return self._perform_action(request, slug, 'change_type')