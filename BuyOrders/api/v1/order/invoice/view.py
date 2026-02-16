# api/v1/orders/invoice/views.py

"""
API endpoint for managing Invoice documents.

Provides complete CRUD operations and essential workflow actions:
  - Linking purchase orders
  - Managing payment status
  - Cancelling invoices

All custom actions are validated against business rules and fully documented.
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
    action_add_purchase_orders_decorator,
    action_mark_as_paid_decorator,
    action_mark_as_unpaid_decorator,
    action_cancel_invoice_decorator,
)
from .utils import action_handler

from apps.orders.documents import Invoice
from apps.orders.serializers import InvoiceSerializer, InvoiceSerializerPOST
from utils.CustomAPIView.api_view import CustomAPIView


@method_decorator(name='bulk_post_request', decorator=bulk_post_request_decorator)
@method_decorator(name='single_post_request', decorator=single_post_request_decorator)
@method_decorator(name='bulk_patch_request', decorator=bulk_patch_request_decorator)
@method_decorator(name='single_patch_request', decorator=single_patch_request_decorator)
@method_decorator(name='bulk_get', decorator=bulk_get_decorator)
@method_decorator(name='single_get', decorator=single_get_decorator)
@method_decorator(name='bulk_delete_request', decorator=bulk_delete_request_decorator)
@method_decorator(name='single_delete_request', decorator=single_delete_request_decorator)
@method_decorator(name='action_add_purchase_orders', decorator=action_add_purchase_orders_decorator)
@method_decorator(name='action_mark_as_paid', decorator=action_mark_as_paid_decorator)
@method_decorator(name='action_mark_as_unpaid', decorator=action_mark_as_unpaid_decorator)
@method_decorator(name='action_cancel_invoice', decorator=action_cancel_invoice_decorator)
class InvoiceAPIView(CustomAPIView):
    """
    Comprehensive API view for Invoice management with workflow support.

    Supports standard CRUD and critical business actions required
    for invoice lifecycle management in a purchasing system.
    """

    model = Invoice
    lookup_field = 'id'
    ordering_fields = '-created_at__date'

    serializer_class = {
        'GET': InvoiceSerializer,
        'POST': InvoiceSerializerPOST,
        'PATCH': InvoiceSerializer,
        'PERFORM_ACTION': {}
    }

    allowed_roles = {
        'GET': ['admin', 'finance', 'purchaser'],
        'POST': ['admin', 'finance'],
        'PATCH': ['admin', 'finance'],
        'DELETE': ['admin'],
    }

    elasticsearch_index_name = 'invoice'
    elasticsearch_fields = ["invoice_number", "title", "description", "seller__name", "is_paid"]

    def get_queryset(self):
        """
        Base queryset for list and detail operations.

        Returns all Invoice documents. Can be extended with status-based filtering.
        """
        return Invoice.objects()

    def _perform_action(self, request, slug=None, action_type: str = ''):
        """
        Centralized method for executing all custom workflow actions.

        Extracts username and delegates to the unified action_handler utility.

        Args:
            request: Incoming DRF request object.
            slug (str, optional): Invoice ID.
            action_type (str): Specific action to perform.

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

    def action_add_purchase_orders(self, request, slug=None):
        """Link multiple PurchaseOrders to this invoice and update their have_factor flag."""
        return self._perform_action(request, slug, 'add_purchase_orders')

    def action_mark_as_paid(self, request, slug=None):
        """Mark the invoice as fully paid."""
        return self._perform_action(request, slug, 'mark_as_paid')

    def action_mark_as_unpaid(self, request, slug=None):
        """Revert the invoice payment status to unpaid."""
        return self._perform_action(request, slug, 'mark_as_unpaid')

    def action_cancel_invoice(self, request, slug=None):
        """Cancel the invoice and detach linked purchase orders if needed."""
        return self._perform_action(request, slug, 'cancel_invoice')