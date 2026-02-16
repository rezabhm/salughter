# api/v1/orders/order/views.py
"""
API View for Order management.

Provides full CRUD operations and comprehensive workflow actions
including attachment confirmation, verification, cancellation,
and field modifications with strict status-based permissions.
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
    action_attachment_status_decorator,
    action_verified_decorator,
    action_cancelled_decorator,
    action_change_customer_decorator,
    action_change_car_decorator,
)
from .utils import action_handler

from apps.order.documents import Order
from apps.order.serializer import OrderSerializer, OrderSerializerPOST
from utils.CustomAPIView.api_view import CustomAPIView


@method_decorator(name='bulk_post_request', decorator=bulk_post_request_decorator)
@method_decorator(name='single_post_request', decorator=single_post_request_decorator)
@method_decorator(name='bulk_patch_request', decorator=bulk_patch_request_decorator)
@method_decorator(name='single_patch_request', decorator=single_patch_request_decorator)
@method_decorator(name='bulk_get', decorator=bulk_get_decorator)
@method_decorator(name='single_get', decorator=single_get_decorator)
@method_decorator(name='bulk_delete_request', decorator=bulk_delete_request_decorator)
@method_decorator(name='single_delete_request', decorator=single_delete_request_decorator)
@method_decorator(name='action_attachment_status', decorator=action_attachment_status_decorator)
@method_decorator(name='action_verified', decorator=action_verified_decorator)
@method_decorator(name='action_cancelled', decorator=action_cancelled_decorator)
@method_decorator(name='action_change_customer', decorator=action_change_customer_decorator)
@method_decorator(name='action_change_car', decorator=action_change_car_decorator)
class OrderAPIView(CustomAPIView):
    """
    Comprehensive API endpoint for managing customer Orders.

    Supports standard CRUD and rich workflow actions with status-aware
    business rules and full Swagger documentation.
    """

    model = Order
    lookup_field = 'id'
    ordering_fields = '-create__date'

    serializer_class = {
        'GET': OrderSerializer,
        'POST': OrderSerializerPOST,
        'PATCH': OrderSerializer,
        'PERFORM_ACTION': {}
    }

    allowed_roles = {
        'GET': ['admin', 'manager'],
        'POST': ['admin'],
        'PATCH': ['admin'],
        'DELETE': ['admin'],
    }

    elasticsearch_index_name = 'order'
    elasticsearch_fields = ["customer", "car__car", "car__driver"]

    def get_queryset(self):
        return Order.objects()

    def _perform_action(self, request, slug=None, action_type: str = ''):
        user = request.user_payload.get('username', 'unknown')
        return action_handler(
            user=user,
            slug_id=slug,
            lookup_field=self.lookup_field,
            action_type=action_type,
            validated_data=request.data,
        )

    # Workflow actions
    def action_attachment_status(self, request, slug=None):
        """Confirm or revoke attachment for the order."""
        return self._perform_action(request, slug, 'attachment_status')

    def action_verified(self, request, slug=None):
        """Verify or revert verification of the order."""
        return self._perform_action(request, slug, 'verified')

    def action_cancelled(self, request, slug=None):
        """Cancel the order."""
        return self._perform_action(request, slug, 'cancelled')

    # Field modification actions
    def action_change_customer(self, request, slug=None):
        """Update customer name (only before attachment)."""
        return self._perform_action(request, slug, 'change_customer')

    def action_change_car(self, request, slug=None):
        """Update assigned vehicle."""
        return self._perform_action(request, slug, 'change_car')