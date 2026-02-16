# api/v1/orders/purchase_order/views.py

"""
API endpoint for managing PurchaseOrder documents.

Provides complete CRUD operations and full workflow support for the
multi-step purchase request lifecycle: finance approval → purchaser approval →
purchase execution → receipt → completion or cancellation.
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
    action_approved_by_finance_decorator,
    action_approved_by_purchaser_decorator,
    action_purchased_decorator,
    action_received_decorator,
    action_done_decorator,
    action_cancelled_decorator,
)
from .utils import action_handler

from apps.orders.documents import PurchaseOrder
from apps.orders.serializers import PurchaseOrderSerializer, PurchaseOrderSerializerPOST
from utils.CustomAPIView.api_view import CustomAPIView


@method_decorator(name='bulk_post_request', decorator=bulk_post_request_decorator)
@method_decorator(name='single_post_request', decorator=single_post_request_decorator)
@method_decorator(name='bulk_patch_request', decorator=bulk_patch_request_decorator)
@method_decorator(name='single_patch_request', decorator=single_patch_request_decorator)
@method_decorator(name='bulk_get', decorator=bulk_get_decorator)
@method_decorator(name='single_get', decorator=single_get_decorator)
@method_decorator(name='bulk_delete_request', decorator=bulk_delete_request_decorator)
@method_decorator(name='single_delete_request', decorator=single_delete_request_decorator)
@method_decorator(name='action_approved_by_finance', decorator=action_approved_by_finance_decorator)
@method_decorator(name='action_approved_by_purchaser', decorator=action_approved_by_purchaser_decorator)
@method_decorator(name='action_purchased', decorator=action_purchased_decorator)
@method_decorator(name='action_received', decorator=action_received_decorator)
@method_decorator(name='action_done', decorator=action_done_decorator)
@method_decorator(name='action_cancelled', decorator=action_cancelled_decorator)
class PurchaseOrderAPIView(CustomAPIView):
    """
    Comprehensive API view for PurchaseOrder lifecycle management.

    Supports full CRUD and all required workflow transitions
    with strict status validation and role-based access control.
    """

    model = PurchaseOrder
    lookup_field = 'id'
    ordering_fields = '-created_at__date'

    serializer_class = {
        'GET': PurchaseOrderSerializer,
        'POST': PurchaseOrderSerializerPOST,
        'PATCH': PurchaseOrderSerializer,
        'PERFORM_ACTION': {}
    }

    allowed_roles = {
        'GET': ['admin', 'finance', 'purchaser'],
        'POST': ['admin', 'purchaser'],
        'PATCH': ['admin', 'purchaser'],
        'DELETE': ['admin'],
    }

    elasticsearch_index_name = 'purchase_order'
    elasticsearch_fields = [
        "product__product_name",
        "status",
        "estimated_price",
        "final_price",
        "planned_purchase_date",
        "required_deadline"
    ]

    def get_queryset(self):
        """
        Base queryset for list and detail views.

        Returns all PurchaseOrder documents. Extendable for filtering by status, date, etc.
        """
        return PurchaseOrder.objects()

    def _perform_action(self, request, slug=None, action_type: str = ''):
        """
        Centralized dispatcher for all custom workflow actions.

        Extracts username and delegates to unified action_handler.

        Args:
            request: DRF request object.
            slug (str, optional): PurchaseOrder ID.
            action_type (str): Workflow action to execute.

        Returns:
            JsonResponse: Result from action_handler.
        """
        user = request.user_payload.get('username', 'unknown')
        return action_handler(
            user=user,
            slug_id=slug,
            lookup_field=self.lookup_field,
            action_type=action_type,
            validated_data=request.data
        )

    def action_approved_by_finance(self, request, slug=None):
        """Finance department approval or rejection of the purchase request."""
        return self._perform_action(request, slug, 'approved_by_finance')

    def action_approved_by_purchaser(self, request, slug=None):
        """Purchaser approval with estimated price and planned date."""
        return self._perform_action(request, slug, 'approved_by_purchaser')

    def action_purchased(self, request, slug=None):
        """Record purchase execution and final negotiated price."""
        return self._perform_action(request, slug, 'purchased')

    def action_received(self, request, slug=None):
        """Record goods receipt and factor/invoice status."""
        return self._perform_action(request, slug, 'received')

    def action_done(self, request, slug=None):
        """Finalize and close the completed purchase order."""
        return self._perform_action(request, slug, 'done')

    def action_cancelled(self, request, slug=None):
        """Cancel the purchase order at any stage before completion."""
        return self._perform_action(request, slug, 'cancelled')