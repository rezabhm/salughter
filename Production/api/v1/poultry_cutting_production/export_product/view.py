# api/v1/poultry_cutting_production/export_product/views.py
"""
API endpoint for managing PoultryCuttingExportProduct documents.

Provides full CRUD operations and verification workflow
for finished products delivered from cutting line.
"""

from django.utils.decorators import method_decorator

from api.v1.poultry_cutting_production.export_product.swagger_decorator import (
    bulk_post_request_decorator,
    single_post_request_decorator,
    bulk_patch_request_decorator,
    single_patch_request_decorator,
    bulk_get_decorator,
    single_get_decorator,
    bulk_delete_request_decorator,
    single_delete_request_decorator,
    action_verify_decorator,
)
from api.v1.poultry_cutting_production.export_product.utils import action_handler

from apps.poultry_cutting_production.documents import PoultryCuttingExportProduct
from apps.poultry_cutting_production.serializers.poultry_cutting_export_product_serializer import (
    PoultryCuttingExportProductSerializer,
    PoultryCuttingExportProductSerializerPOST,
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
class PoultryCuttingExportProductAPIView(CustomAPIView):
    """
    Comprehensive API for managing exported products from poultry cutting.

    Supports verification workflow by receiver delivery unit.
    """

    model = PoultryCuttingExportProduct
    lookup_field = 'id'
    ordering_fields = '-create__date'

    serializer_class = {
        'GET': PoultryCuttingExportProductSerializer,
        'POST': PoultryCuttingExportProductSerializerPOST,
        'PATCH': PoultryCuttingExportProductSerializer,
        'PERFORM_ACTION': {}
    }

    allowed_roles = {
        'GET': ['admin', 'warehouse_manager', 'delivery_unit'],
        'POST': ['admin', 'production_manager'],
        'PATCH': ['admin'],
        'DELETE': ['admin'],
        'PERFORM_ACTION': ['admin', 'delivery_unit'],  # Only delivery unit can verify
    }

    elasticsearch_index_name = 'poultry_cutting_export_product'
    elasticsearch_fields = [
        "product__product",
        "receiver_delivery_unit",
        "verified__status",
        "poultry_cutting_production_series__id",
    ]

    def get_queryset(self):
        return PoultryCuttingExportProduct.objects().order_by(self.ordering_fields)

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
        """Verify or unverify the export product by receiver unit."""
        return self._perform_action(request, slug, 'verify')