# api/v1/sale/truck_loading/views.py
"""
API endpoint for managing TruckLoading documents.

Provides full CRUD operations and comprehensive workflow actions
for the complete truck loading/unloading lifecycle with strict level-based controls.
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
    action_first_weighting_decorator,
    action_last_weighting_decorator,
    action_exit_decorator,
    action_cancel_decorator,
    action_change_car_decorator,
    action_change_buyer_decorator,
)
from .utils import action_handler

from apps.sale.documents import TruckLoading
from apps.sale.serializer import TruckLoadingSerializer, TruckLoadingSerializerPOST
from utils.CustomAPIView.api_view import CustomAPIView


@method_decorator(name='bulk_post_request', decorator=bulk_post_request_decorator)
@method_decorator(name='single_post_request', decorator=single_post_request_decorator)
@method_decorator(name='bulk_patch_request', decorator=bulk_patch_request_decorator)
@method_decorator(name='single_patch_request', decorator=single_patch_request_decorator)
@method_decorator(name='bulk_get', decorator=bulk_get_decorator)
@method_decorator(name='single_get', decorator=single_get_decorator)
@method_decorator(name='bulk_delete_request', decorator=bulk_delete_request_decorator)
@method_decorator(name='single_delete_request', decorator=single_delete_request_decorator)
@method_decorator(name='action_first_weighting', decorator=action_first_weighting_decorator)
@method_decorator(name='action_last_weighting', decorator=action_last_weighting_decorator)
@method_decorator(name='action_exit', decorator=action_exit_decorator)
@method_decorator(name='action_cancel', decorator=action_cancel_decorator)
@method_decorator(name='action_change_car', decorator=action_change_car_decorator)
@method_decorator(name='action_change_buyer', decorator=action_change_buyer_decorator)
class TruckLoadingAPIView(CustomAPIView):
    """
    Comprehensive API for truck loading/unloading workflow management.

    Supports full lifecycle transitions and safe field modifications
    with strict validation based on current process level.
    """

    model = TruckLoading
    lookup_field = 'id'
    ordering_fields = '-create_at__date'

    serializer_class = {
        'GET': TruckLoadingSerializer,
        'POST': TruckLoadingSerializerPOST,
        'PATCH': TruckLoadingSerializer,
        'PERFORM_ACTION': {}
    }

    allowed_roles = {
        'GET': ['admin', 'warehouse_manager', 'scale_operator'],
        'POST': ['admin', 'warehouse_manager'],
        'PATCH': ['admin'],
        'DELETE': ['admin'],
    }

    elasticsearch_index_name = 'truck_loading'
    elasticsearch_fields = [
        "car__car",
        "car__driver",
        "buyer",
        "level",
        "first_weight__weight",
        "last_weight__weight",
    ]

    def get_queryset(self):
        return TruckLoading.objects().order_by(self.ordering_fields)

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
    def action_first_weighting(self, request, slug=None):
        """Record initial truck weight and advance process."""
        return self._perform_action(request, slug, 'first_weighting')

    def action_last_weighting(self, request, slug=None):
        """Record final loaded weight."""
        return self._perform_action(request, slug, 'last_weighting')

    def action_exit(self, request, slug=None):
        """Complete the loading process and record exit."""
        return self._perform_action(request, slug, 'exit')

    def action_cancel(self, request, slug=None):
        """Cancel the loading operation."""
        return self._perform_action(request, slug, 'cancel')

    # Field modification actions
    def action_change_car(self, request, slug=None):
        """Update assigned vehicle (only at entrance)."""
        return self._perform_action(request, slug, 'change_car')

    def action_change_buyer(self, request, slug=None):
        """Update buyer information."""
        return self._perform_action(request, slug, 'change_buyer')