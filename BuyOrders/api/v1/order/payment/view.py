# api/v1/orders/payment/views.py

"""
API endpoint for managing Payment documents.

Provides complete CRUD operations and essential financial workflow actions:
  - Confirming payments
  - Cancelling payments
  - Issuing refunds
  - Linking payments to invoices

All actions include business rule validation and comprehensive Swagger documentation.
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
    action_confirm_payment_decorator,
    action_cancel_payment_decorator,
    action_refund_payment_decorator,
    action_attach_to_invoice_decorator,
)
from .utils import action_handler

from apps.orders.documents import Payment
from apps.orders.serializers import PaymentSerializer, PaymentSerializerPOST
from utils.CustomAPIView.api_view import CustomAPIView


@method_decorator(name='bulk_post_request', decorator=bulk_post_request_decorator)
@method_decorator(name='single_post_request', decorator=single_post_request_decorator)
@method_decorator(name='bulk_patch_request', decorator=bulk_patch_request_decorator)
@method_decorator(name='single_patch_request', decorator=single_patch_request_decorator)
@method_decorator(name='bulk_get', decorator=bulk_get_decorator)
@method_decorator(name='single_get', decorator=single_get_decorator)
@method_decorator(name='bulk_delete_request', decorator=bulk_delete_request_decorator)
@method_decorator(name='single_delete_request', decorator=single_delete_request_decorator)
@method_decorator(name='action_confirm_payment', decorator=action_confirm_payment_decorator)
@method_decorator(name='action_cancel_payment', decorator=action_cancel_payment_decorator)
@method_decorator(name='action_refund_payment', decorator=action_refund_payment_decorator)
@method_decorator(name='action_attach_to_invoice', decorator=action_attach_to_invoice_decorator)
class PaymentAPIView(CustomAPIView):
    """
    Full-featured API view for Payment management with financial workflow support.

    Enables secure recording and lifecycle management of financial transactions
    linked to invoices in the purchasing system.
    """

    model = Payment
    lookup_field = 'id'
    ordering_fields = '-created_at__date'  # Most recent payments first

    serializer_class = {
        'GET': PaymentSerializer,
        'POST': PaymentSerializerPOST,
        'PATCH': PaymentSerializer,
        'PERFORM_ACTION': {}
    }

    allowed_roles = {
        'GET': ['admin', 'finance'],
        'POST': ['admin', 'finance'],
        'PATCH': ['admin', 'finance'],
        'DELETE': ['admin'],
    }

    elasticsearch_index_name = 'payment'
    elasticsearch_fields = [
        "amount",
        "payment_type",
        "payment_description",
        "from_account__owner_name",
        "to_account__owner_name",
        "invoice__invoice_number"
    ]

    def get_queryset(self):
        """
        Base queryset for list and detail operations.

        Returns all Payment documents. Can be extended with filters
        (e.g., by invoice, date range, or status).
        """
        return Payment.objects()

    def _perform_action(self, request, slug=None, action_type: str = ''):
        """
        Centralized dispatcher for all custom workflow actions.

        Extracts authenticated username and routes to unified action_handler.

        Args:
            request: DRF request object.
            slug (str, optional): Payment ID.
            action_type (str): Action to perform.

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

    def action_confirm_payment(self, request, slug=None):
        """Manually confirm a pending payment after verification."""
        return self._perform_action(request, slug, 'confirm_payment')

    def action_cancel_payment(self, request, slug=None):
        """Cancel a payment that has not yet been settled."""
        return self._perform_action(request, slug, 'cancel_payment')

    def action_refund_payment(self, request, slug=None):
        """Initiate a refund for a confirmed payment."""
        return self._perform_action(request, slug, 'refund_payment')

    def action_attach_to_invoice(self, request, slug=None):
        """Link this payment to a specific invoice for reconciliation."""
        return self._perform_action(request, slug, 'attach_to_invoice')