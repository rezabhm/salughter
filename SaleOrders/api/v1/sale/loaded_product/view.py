# api/v1/sale/loaded_product/views.py
"""
API endpoint for managing LoadedProduct documents.

Provides full CRUD operations and controlled field modifications
based on the parent TruckLoading workflow stage.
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
    action_change_product_decorator,
    action_change_price_decorator,
    action_change_pricing_basis_decorator,
    action_change_car_decorator,
)
from .utils import action_handler

from apps.sale.documents import LoadedProduct
from apps.sale.serializer import LoadedProductSerializer, LoadedProductSerializerPOST
from utils.CustomAPIView.api_view import CustomAPIView


@method_decorator(name='bulk_post_request', decorator=bulk_post_request_decorator)
@method_decorator(name='single_post_request', decorator=single_post_request_decorator)
@method_decorator(name='bulk_patch_request', decorator=bulk_patch_request_decorator)
@method_decorator(name='single_patch_request', decorator=single_patch_request_decorator)
@method_decorator(name='bulk_get', decorator=bulk_get_decorator)
@method_decorator(name='single_get', decorator=single_get_decorator)
@method_decorator(name='bulk_delete_request', decorator=bulk_delete_request_decorator)
@method_decorator(name='single_delete_request', decorator=single_delete_request_decorator)
@method_decorator(name='action_change_product', decorator=action_change_product_decorator)
@method_decorator(name='action_change_price', decorator=action_change_price_decorator)
@method_decorator(name='action_change_pricing_basis', decorator=action_change_pricing_basis_decorator)
@method_decorator(name='action_change_car', decorator=action_change_car_decorator)
class LoadedProductAPIView(CustomAPIView):
    """
    Comprehensive API for managing products loaded onto trucks.

    Supports CRUD and safe modifications restricted by loading workflow stage.
    """

    model = LoadedProduct
    lookup_field = 'id'
    ordering_fields = '-created__date'

    serializer_class = {
        'GET': LoadedProductSerializer,
        'POST': LoadedProductSerializerPOST,
        'PATCH': LoadedProductSerializer,
        'PERFORM_ACTION': {}
    }

    allowed_roles = {
        'GET': ['admin', 'warehouse_manager'],
        'POST': ['admin'],
        'PATCH': ['admin'],
        'DELETE': ['admin'],
    }

    elasticsearch_index_name = 'loaded_product'
    elasticsearch_fields = [
        "product__product",
        "product__product_owner",
        "price",
        "is_weight_base",
        "car__car__car",
        "car__buyer",
    ]

    def get_queryset(self):
        return LoadedProduct.objects().order_by(self.ordering_fields)

    def _perform_action(self, request, slug=None, action_type: str = ''):
        user = request.user_payload.get('username', 'unknown')
        return action_handler(
            user=user,
            slug_id=slug,
            lookup_field=self.lookup_field,
            action_type=action_type,
            validated_data=request.data,
        )

    def action_change_product(self, request, slug=None):
        """Update the loaded product."""
        return self._perform_action(request, slug, 'change_product')

    def action_change_price(self, request, slug=None):
        """Update unit price."""
        return self._perform_action(request, slug, 'change_price')

    def action_change_pricing_basis(self, request, slug=None):
        """Toggle between weight/count based pricing."""
        return self._perform_action(request, slug, 'change_pricing_basis')

    def action_change_car(self, request, slug=None):
        """Reassign to different truck loading process."""
        return self._perform_action(request, slug, 'change_car')