# api/v1/orders/order_item/views.py
"""
API endpoint for managing OrderItem documents.

Provides full CRUD operations and field-level modification actions
(change_product, change_quantity, change_weight) for granular control.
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
    action_change_product_decorator,
    action_change_quantity_decorator,
    action_change_weight_decorator,
)
from .utils import action_handler

from apps.order.documents import OrderItem
from apps.order.serializer import OrderItemSerializer, OrderItemSerializerPOST
from utils.CustomAPIView.api_view import CustomAPIView


@method_decorator(name='bulk_post_request', decorator=bulk_post_request_decorator)
@method_decorator(name='single_post_request', decorator=single_post_request_decorator)
@method_decorator(name='bulk_patch_request', decorator=bulk_patch_request_decorator)
@method_decorator(name='single_patch_request', decorator=single_patch_request_decorator)
@method_decorator(name='bulk_get', decorator=bulk_get_decorator)
@method_decorator(name='single_get', decorator=single_get_decorator)
@method_decorator(name='bulk_delete_request', decorator=bulk_delete_request_decorator)
@method_decorator(name='single_delete_request', decorator=single_delete_request_decorator)
@method_decorator(name='action_change_product', decorator=action_change_product_decorator)
@method_decorator(name='action_change_quantity', decorator=action_change_quantity_decorator)
@method_decorator(name='action_change_weight', decorator=action_change_weight_decorator)
class OrderItemAPIView(CustomAPIView):
    """
    Comprehensive API for OrderItem management with field-level actions.
    """

    model = OrderItem
    lookup_field = 'id'
    ordering_fields = '-create__date'

    serializer_class = {
        'GET': OrderItemSerializer,
        'POST': OrderItemSerializerPOST,
        'PATCH': OrderItemSerializer,
        'PERFORM_ACTION': {}
    }

    allowed_roles = {
        'GET': ['admin', 'manager'],
        'POST': ['admin'],
        'PATCH': ['admin'],
        'DELETE': ['admin'],
    }

    elasticsearch_index_name = 'order_item'
    elasticsearch_fields = ["product", "weight", "number", "order__customer", "order__id"]

    def get_queryset(self):
        return OrderItem.objects().order_by(self.ordering_fields)

    def _perform_action(self, request, slug=None, action_type: str = ''):
        user = request.user_payload.get('username', 'unknown')
        return action_handler(
            user=user,
            slug_id=slug,
            lookup_field=self.lookup_field,
            action_type=action_type,
            validated_data=request.data,
        )

    def action_change_product(self, request, slug=None):
        """Update product name/description."""
        return self._perform_action(request, slug, 'change_product')

    def action_change_quantity(self, request, slug=None):
        """Update item quantity (number)."""
        return self._perform_action(request, slug, 'change_quantity')

    def action_change_weight(self, request, slug=None):
        """Update weight per unit."""
        return self._perform_action(request, slug, 'change_weight')