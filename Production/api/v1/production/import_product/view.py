# api/v1/production/import_product/views.py
"""
API endpoints for managing import products in production.

Includes:
- Vehicle imports with 7-step weighing and loss tracking
- Warehouse imports with production timing
- Full workflow control (plan, verify, cancel, step progression)
"""

from django.utils.decorators import method_decorator

from .swagger_decorator import (
    # Vehicle import decorators
    bulk_post_request_decorator,
    single_post_request_decorator,
    bulk_patch_request_decorator,
    single_patch_request_decorator,
    bulk_get_decorator,
    single_get_decorator,
    bulk_delete_request_decorator,
    single_delete_request_decorator,
    action_planned_decorator,
    action_cancel_decorator,
    action_verify_decorator,
    action_first_step_decorator,
    action_second_step_decorator,
    action_third_step_decorator,
    action_fourth_step_decorator,
    action_fifth_step_decorator,
    action_sixth_step_decorator,
    action_seventh_step_decorator,

    # Warehouse import decorators
    bulk_post_request_from_warehouse_decorator,
    single_post_request_from_warehouse_decorator,
    bulk_patch_request_from_warehouse_decorator,
    single_patch_request_from_warehouse_decorator,
    bulk_get_from_warehouse_decorator,
    single_get_from_warehouse_decorator,
    bulk_delete_request_from_warehouse_decorator,
    single_delete_request_from_warehouse_decorator,
    action_planned_from_warehouse_decorator,
    action_cancel_from_warehouse_decorator,
    action_verify_from_warehouse_decorator,
    action_start_from_warehouse_decorator,
    action_finish_from_warehouse_decorator,
)
from .utils import action_handler

from apps.production.documents import ImportProduct, ImportProductFromWareHouse
from apps.production.serializers.import_product_serializer import (
    ImportProductSerializer, ImportProductSerializerPOST,
    ImportProductFromWareHouseSerializer, ImportProductFromWareHouseSerializerPOST,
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
@method_decorator(name='action_planned', decorator=action_planned_decorator)
@method_decorator(name='action_cancel', decorator=action_cancel_decorator)
@method_decorator(name='action_verify', decorator=action_verify_decorator)
@method_decorator(name='action_first_step', decorator=action_first_step_decorator)
@method_decorator(name='action_second_step', decorator=action_second_step_decorator)
@method_decorator(name='action_third_step', decorator=action_third_step_decorator)
@method_decorator(name='action_fourth_step', decorator=action_fourth_step_decorator)
@method_decorator(name='action_fifth_step', decorator=action_fifth_step_decorator)
@method_decorator(name='action_sixth_step', decorator=action_sixth_step_decorator)
@method_decorator(name='action_seventh_step', decorator=action_seventh_step_decorator)
class ImportProductByCarAPIView(CustomAPIView):
    """
    API for vehicle-based imports with 7-step slaughter process.
    """

    model = ImportProduct
    lookup_field = 'id'
    ordering_fields = '-create__date'

    serializer_class = {
        'GET': ImportProductSerializer,
        'POST': ImportProductSerializerPOST,
        'PATCH': ImportProductSerializer,
        'PERFORM_ACTION': {}
    }

    allowed_roles = {
        'GET': ['admin', 'scale_operator', 'quality_control'],
        'POST': ['admin', 'warehouse_manager'],
        'PATCH': ['admin'],
        'DELETE': ['admin'],
        'PERFORM_ACTION': ['admin', 'scale_operator', 'production_manager'],
    }

    elasticsearch_index_name = 'import_product'
    elasticsearch_fields = [
        "level",
        "slaughter_type",
        "order_type",
        "car__car",
        "agriculture__agriculture",
    ]

    def get_queryset(self):
        return ImportProduct.objects().order_by(self.ordering_fields)

    def _perform_action(self, request, slug=None, action_type: str = ''):
        user = request.user_payload.get('username', 'unknown')
        return action_handler(
            user=user,
            slug_id=slug,
            lookup_field=self.lookup_field,
            action_type=action_type,
            validated_data=request.data,
            model=ImportProduct,
        )

    # Status actions
    def action_planned(self, request, slug=None): return self._perform_action(request, slug, 'is_planned')
    def action_cancel(self, request, slug=None): return self._perform_action(request, slug, 'is_cancelled')
    def action_verify(self, request, slug=None): return self._perform_action(request, slug, 'is_verified')

    # Step actions (action_type as string "1" to "7")
    def action_first_step(self, request, slug=None): return self._perform_action(request, slug, '1')
    def action_second_step(self, request, slug=None): return self._perform_action(request, slug, '2')
    def action_third_step(self, request, slug=None): return self._perform_action(request, slug, '3')
    def action_fourth_step(self, request, slug=None): return self._perform_action(request, slug, '4')
    def action_fifth_step(self, request, slug=None): return self._perform_action(request, slug, '5')
    def action_sixth_step(self, request, slug=None): return self._perform_action(request, slug, '6')
    def action_seventh_step(self, request, slug=None): return self._perform_action(request, slug, '7')


@method_decorator(name='bulk_post_request', decorator=bulk_post_request_from_warehouse_decorator)
@method_decorator(name='single_post_request', decorator=single_post_request_from_warehouse_decorator)
@method_decorator(name='bulk_patch_request', decorator=bulk_patch_request_from_warehouse_decorator)
@method_decorator(name='single_patch_request', decorator=single_patch_request_from_warehouse_decorator)
@method_decorator(name='bulk_get', decorator=bulk_get_from_warehouse_decorator)
@method_decorator(name='single_get', decorator=single_get_from_warehouse_decorator)
@method_decorator(name='bulk_delete_request', decorator=bulk_delete_request_from_warehouse_decorator)
@method_decorator(name='single_delete_request', decorator=single_delete_request_from_warehouse_decorator)
@method_decorator(name='action_planned', decorator=action_planned_from_warehouse_decorator)
@method_decorator(name='action_cancel', decorator=action_cancel_from_warehouse_decorator)
@method_decorator(name='action_verify', decorator=action_verify_from_warehouse_decorator)
@method_decorator(name='action_start', decorator=action_start_from_warehouse_decorator)
@method_decorator(name='action_finish', decorator=action_finish_from_warehouse_decorator)
class ImportProductFromWareHouseAPIView(CustomAPIView):
    """
    API for warehouse-based imports to production.
    """

    model = ImportProductFromWareHouse
    lookup_field = 'id'
    ordering_fields = '-create_date__date'

    serializer_class = {
        'GET': ImportProductFromWareHouseSerializer,
        'POST': ImportProductFromWareHouseSerializerPOST,
        'PATCH': ImportProductFromWareHouseSerializer,
        'PERFORM_ACTION': {}
    }

    allowed_roles = {
        'GET': ['admin', 'warehouse_manager'],
        'POST': ['admin', 'warehouse_manager'],
        'PATCH': ['admin'],
        'DELETE': ['admin'],
        'PERFORM_ACTION': ['admin', 'warehouse_manager'],
    }

    elasticsearch_index_name = 'import_product_from_warehouse'
    elasticsearch_fields = [
        "product_description__warehouse_unit",
        "is_verified__status",
    ]

    def get_queryset(self):
        return ImportProductFromWareHouse.objects().order_by(self.ordering_fields)

    def _perform_action(self, request, slug=None, action_type: str = ''):
        user = request.user_payload.get('username', 'unknown')
        return action_handler(
            user=user,
            slug_id=slug,
            lookup_field=self.lookup_field,
            action_type=action_type,
            validated_data=request.data,
            model=ImportProductFromWareHouse,
        )

    def action_planned(self, request, slug=None): return self._perform_action(request, slug, 'is_planned')
    def action_cancel(self, request, slug=None): return self._perform_action(request, slug, 'is_cancelled')
    def action_verify(self, request, slug=None): return self._perform_action(request, slug, 'is_verified')
    def action_start(self, request, slug=None): return self._perform_action(request, slug, 'production_start_date')
    def action_finish(self, request, slug=None): return self._perform_action(request, slug, 'production_finished_date')