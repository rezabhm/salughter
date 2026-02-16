# api/v1/warehouse/transaction/views.py
"""
API endpoint for managing Transaction documents.

Provides full CRUD operations and workflow actions
for verifying transactions and pre-verification corrections.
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
    action_verify_decorator,
    action_change_quantity_decorator,
    action_change_storage_location_decorator,
    action_add_description_decorator,
)
from .utils import action_handler

from apps.warehouse.documents import Transaction
from apps.warehouse.serializer import TransactionSerializer, TransactionSerializerPOST
from utils.CustomAPIView.api_view import CustomAPIView


@method_decorator(name='bulk_post_request', decorator=bulk_post_request_decorator)
@method_decorator(name='single_post_request', decorator=single_post_request_decorator)
@method_decorator(name='bulk_patch_request', decorator=bulk_patch_request_decorator)
@method_decorator(name='single_patch_request', decorator=single_patch_request_decorator)
@method_decorator(name='bulk_get', decorator=bulk_get_decorator)
@method_decorator(name='single_get', decorator=single_get_decorator)
@method_decorator(name='bulk_delete_request', decorator=bulk_delete_request_decorator)
@method_decorator(name='single_delete_request', decorator=single_delete_request_decorator)
@method_decorator(name='action_verify', decorator=action_verify_decorator)
@method_decorator(name='action_change_quantity', decorator=action_change_quantity_decorator)
@method_decorator(name='action_change_storage_location', decorator=action_change_storage_location_decorator)
@method_decorator(name='action_add_description', decorator=action_add_description_decorator)
class TransactionAPIView(CustomAPIView):
    """
    Comprehensive API for managing inventory transactions.

    Supports verification workflow (blocked if warehouse inactive)
    and pre-verification field corrections.
    """

    model = Transaction
    lookup_field = 'id'
    ordering_fields = '-create_date__date'

    serializer_class = {
        'GET': TransactionSerializer,
        'POST': TransactionSerializerPOST,
        'PATCH': TransactionSerializer,
        'PERFORM_ACTION': {}
    }

    allowed_roles = {
        'GET': ['admin', 'warehouse_manager', 'inventory_clerk'],
        'POST': ['admin', 'warehouse_manager'],
        'PATCH': ['admin'],
        'DELETE': ['admin'],
        'PERFORM_ACTION': ['admin', 'warehouse_manager', 'inventory_clerk'],
    }

    elasticsearch_index_name = 'transaction'
    elasticsearch_fields = [
        "is_import",
        "is_verified__status",
        "quantity__weight",
        "quantity__number",
        "inventory__product__product",
        "inventory__warehouse__name",
    ]

    def get_queryset(self):
        return Transaction.objects().order_by(self.ordering_fields)

    def _perform_action(self, request, slug=None, action_type: str = ''):
        user = request.user_payload.get('username', 'unknown')
        return action_handler(
            user=user,
            slug_id=slug,
            lookup_field=self.lookup_field,
            action_type=action_type,
            validated_data=request.data,
        )

    def action_verify(self, request, slug=None):
        """Verify or unverify the transaction."""
        return self._perform_action(request, slug, 'verify')

    def action_change_quantity(self, request, slug=None):
        """Update transaction quantity before verification."""
        return self._perform_action(request, slug, 'change_quantity')

    def action_change_storage_location(self, request, slug=None):
        """Update storage location."""
        return self._perform_action(request, slug, 'change_storage_location')

    def action_add_description(self, request, slug=None):
        """Add or update transaction description."""
        return self._perform_action(request, slug, 'add_description')