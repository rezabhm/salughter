# api/v1/poultry_cutting_production/import_product/views.py
"""
API endpoint for managing PoultryCuttingImportProduct documents.

Provides full CRUD operations and workflow actions
for verification and cancellation of incoming raw materials.
"""

from django.utils.decorators import method_decorator

from api.v1.poultry_cutting_production.import_product.swagger_decorator import (
    bulk_post_request_decorator,
    single_post_request_decorator,
    bulk_patch_request_decorator,
    single_patch_request_decorator,
    bulk_get_decorator,
    single_get_decorator,
    bulk_delete_request_decorator,
    single_delete_request_decorator,
    action_verify_decorator,
    action_cancel_decorator,
)
from api.v1.poultry_cutting_production.import_product.utils import action_handler

from apps.poultry_cutting_production.documents import PoultryCuttingImportProduct
from apps.poultry_cutting_production.serializers.poultry_cutting_import_product_serializer import (
    PoultryCuttingImportProductSerializer,
    PoultryCuttingImportProductSerializerPOST,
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
@method_decorator(name='action_cancel', decorator=action_cancel_decorator)
class PoultryCuttingImportProductAPIView(CustomAPIView):
    """
    Comprehensive API for managing imported raw materials in poultry cutting.

    Supports verification by quality control and cancellation if needed.
    """

    model = PoultryCuttingImportProduct
    lookup_field = 'id'
    ordering_fields = '-create_date__date'

    serializer_class = {
        'GET': PoultryCuttingImportProductSerializer,
        'POST': PoultryCuttingImportProductSerializerPOST,
        'PATCH': PoultryCuttingImportProductSerializer,
        'PERFORM_ACTION': {}
    }

    allowed_roles = {
        'GET': ['admin', 'quality_control', 'production_manager'],
        'POST': ['admin', 'warehouse_manager'],
        'PATCH': ['admin'],
        'DELETE': ['admin'],
        'PERFORM_ACTION': ['admin', 'quality_control'],  # QC can verify/cancel
    }

    elasticsearch_index_name = 'poultry_cutting_import_product'
    elasticsearch_fields = [
        "product__product",
        "dispatch_unit",
        "verified__status",
        "cancelled__status",
        "poultry_cutting_production_series__id",
    ]

    def get_queryset(self):
        return PoultryCuttingImportProduct.objects().order_by(self.ordering_fields)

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
        """Verify or unverify the imported raw material."""
        return self._perform_action(request, slug, 'verify')

    def action_cancel(self, request, slug=None):
        """Cancel the import record."""
        return self._perform_action(request, slug, 'cancel')