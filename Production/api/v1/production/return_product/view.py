# api/v1/production/return_product/views.py
"""
API endpoint for managing ReturnProduct documents.

Provides full CRUD operations and comprehensive workflow/field actions
for return processing and quality assessment.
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
    action_change_return_type_decorator,
    action_change_receiver_unit_decorator,
    action_change_useful_status_decorator,
    action_change_repack_status_decorator,
)
from .utils import action_handler

from apps.production.documents import ReturnProduct
from apps.production.serializers.return_product_serializer import (
    ReturnProductSerializer,
    ReturnProductSerializerPOST,
)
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
@method_decorator(name='action_change_return_type', decorator=action_change_return_type_decorator)
@method_decorator(name='action_change_receiver_unit', decorator=action_change_receiver_unit_decorator)
@method_decorator(name='action_change_useful_status', decorator=action_change_useful_status_decorator)
@method_decorator(name='action_change_repack_status', decorator=action_change_repack_status_decorator)
class ReturnProductAPIView(CustomAPIView):
    """
    Comprehensive API for managing returned products in production.

    Supports verification workflow and detailed field updates.
    """

    model = ReturnProduct
    lookup_field = 'id'
    ordering_fields = '-create__date'

    serializer_class = {
        'GET': ReturnProductSerializer,
        'POST': ReturnProductSerializerPOST,
        'PATCH': ReturnProductSerializer,
        'PERFORM_ACTION': {}
    }

    allowed_roles = {
        'GET': ['admin', 'quality_control', 'production_manager'],
        'POST': ['admin', 'production_manager'],
        'PATCH': ['admin'],
        'DELETE': ['admin'],
        'PERFORM_ACTION': ['admin', 'quality_control'],
    }

    elasticsearch_index_name = 'return_product'
    elasticsearch_fields = [
        "return_type",
        "is_useful",
        "is_repack",
        "verified__status",
        "receiver_delivery_unit",
        "product__product",
    ]

    def get_queryset(self):
        return ReturnProduct.objects().order_by(self.ordering_fields)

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
        """Verify or unverify the return with quality assessment."""
        return self._perform_action(request, slug, 'verify')

    def action_change_return_type(self, request, slug=None):
        """Update return type."""
        return self._perform_action(request, slug, 'change_return_type')

    def action_change_receiver_unit(self, request, slug=None):
        """Update receiving unit."""
        return self._perform_action(request, slug, 'change_receiver_unit')

    def action_change_useful_status(self, request, slug=None):
        """Mark as useful or not."""
        return self._perform_action(request, slug, 'change_useful_status')

    def action_change_repack_status(self, request, slug=None):
        """Indicate repackaging need."""
        return self._perform_action(request, slug, 'change_repack_status')