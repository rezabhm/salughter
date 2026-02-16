# api/v1/production/export_product/views.py
"""
API endpoint for managing ExportProduct documents.

Provides full CRUD operations and workflow/field actions
for verification and pre-verification modifications.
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
    action_change_receiver_unit_decorator,
    action_change_product_decorator,
    action_change_product_information_decorator,
)
from .utils import action_handler

from apps.production.documents import ExportProduct
from apps.production.serializers.export_product_serializer import (
    ExportProductSerializer,
    ExportProductSerializerPOST,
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
@method_decorator(name='action_change_receiver_unit', decorator=action_change_receiver_unit_decorator)
@method_decorator(name='action_change_product', decorator=action_change_product_decorator)
@method_decorator(name='action_change_product_information', decorator=action_change_product_information_decorator)
class ExportProductAPIView(CustomAPIView):
    """
    Comprehensive API for managing exported products from production.

    Supports verification by receiver and pre-verification corrections.
    """

    model = ExportProduct
    lookup_field = 'id'
    ordering_fields = '-create__date'

    serializer_class = {
        'GET': ExportProductSerializer,
        'POST': ExportProductSerializerPOST,
        'PATCH': ExportProductSerializer,
        'PERFORM_ACTION': {}
    }

    allowed_roles = {
        'GET': ['admin', 'delivery_unit', 'production_manager'],
        'POST': ['admin', 'production_manager'],
        'PATCH': ['admin'],
        'DELETE': ['admin'],
        'PERFORM_ACTION': ['admin', 'delivery_unit', 'production_manager'],
    }

    elasticsearch_index_name = 'export_product'
    elasticsearch_fields = [
        "product",
        "receiver_delivery_unit",
        "is_verified_by_receiver_delivery_unit_user__status",
        "production_series__id",
    ]

    def get_queryset(self):
        return ExportProduct.objects().order_by(self.ordering_fields)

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
        """Verify or unverify the export by receiver unit."""
        return self._perform_action(request, slug, 'verify')

    def action_change_receiver_unit(self, request, slug=None):
        """Update delivery unit before verification."""
        return self._perform_action(request, slug, 'change_receiver_unit')

    def action_change_product(self, request, slug=None):
        """Update product code/name before verification."""
        return self._perform_action(request, slug, 'change_product')

    def action_change_product_information(self, request, slug=None):
        """Update quantity/weight before verification."""
        return self._perform_action(request, slug, 'change_product_information')