# api/v1/warehouse/inventory/views.py
"""
API endpoint for managing Inventory documents.

Provides full CRUD operations and advanced stock management actions
including quantity adjustment, warehouse transfer, expiry, and repackaging.
"""

from django.utils.decorators import method_decorator

from .swagger_decorator import (
    bulk_post_request_decorator,
    single_post_request_decorator,
    bulk_patch_request_decorator,
    single_patch_request_decorator,
    bulk_get_decorator,
    single_get_decorator,
    bulk_delete_request_decorator,
    single_delete_request_decorator,
    action_adjust_quantity_decorator,
    action_transfer_decorator,
    action_expire_decorator,
    action_repack_decorator,
)
from .utils import action_handler

from apps.warehouse.documents import Inventory
from apps.warehouse.serializer import InventorySerializer, InventorySerializerPOST
from utils.CustomAPIView.api_view import CustomAPIView


@method_decorator(name='bulk_post_request', decorator=bulk_post_request_decorator)
@method_decorator(name='single_post_request', decorator=single_post_request_decorator)
@method_decorator(name='bulk_patch_request', decorator=bulk_patch_request_decorator)
@method_decorator(name='single_patch_request', decorator=single_patch_request_decorator)
@method_decorator(name='bulk_get', decorator=bulk_get_decorator)
@method_decorator(name='single_get', decorator=single_get_decorator)
@method_decorator(name='bulk_delete_request', decorator=bulk_delete_request_decorator)
@method_decorator(name='single_delete_request', decorator=single_delete_request_decorator)
@method_decorator(name='action_adjust_quantity', decorator=action_adjust_quantity_decorator)
@method_decorator(name='action_transfer', decorator=action_transfer_decorator)
@method_decorator(name='action_expire', decorator=action_expire_decorator)
@method_decorator(name='action_repack', decorator=action_repack_decorator)
class InventoryAPIView(CustomAPIView):
    """
    Comprehensive API for real-time inventory management.

    Supports stock adjustments, transfers, expiry handling, and repackaging.
    """

    model = Inventory
    lookup_field = 'id'
    ordering_fields = '-shelf_life__expire_date'  # Expiring soon first

    serializer_class = {
        'GET': InventorySerializer,
        'POST': InventorySerializerPOST,
        'PATCH': InventorySerializer,
        'PERFORM_ACTION': {}
    }

    allowed_roles = {
        'GET': ['admin', 'warehouse_manager', 'inventory_clerk'],
        'POST': ['admin', 'warehouse_manager'],
        'PATCH': ['admin'],
        'DELETE': ['admin'],
        'PERFORM_ACTION': ['admin', 'warehouse_manager', 'inventory_clerk'],
    }

    elasticsearch_index_name = 'inventory'
    elasticsearch_fields = [
        "product__product",
        "warehouse__name",
        "quantity__weight",
        "quantity__number",
        "shelf_life__expire_date",
        "shelf_life__is_perishable",
    ]

    def get_queryset(self):
        return Inventory.objects().order_by(self.ordering_fields)

    def _perform_action(self, request, slug=None, action_type: str = ''):
        user = request.user_payload.get('username', 'unknown')
        return action_handler(
            user=user,
            slug_id=slug,
            lookup_field=self.lookup_field,
            action_type=action_type,
            validated_data=request.data,
        )

    def action_adjust_quantity(self, request, slug=None):
        """Adjust stock level (increase/decrease/set)."""
        return self._perform_action(request, slug, 'adjust_quantity')

    def action_transfer(self, request, slug=None):
        """Transfer stock to another warehouse."""
        return self._perform_action(request, slug, 'transfer')

    def action_expire(self, request, slug=None):
        """Mark stock as expired."""
        return self._perform_action(request, slug, 'expire')

    def action_repack(self, request, slug=None):
        """Flag stock for repackaging."""
        return self._perform_action(request, slug, 'repack')