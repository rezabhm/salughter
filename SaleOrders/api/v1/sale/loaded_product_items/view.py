# api/v1/sale/loaded_product_item/views.py
"""
API endpoint for managing LoadedProductItem documents.

Provides full CRUD operations and controlled modifications to weight/quantity
based on the current stage of the truck loading process.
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
    action_change_weight_decorator,
    action_change_quantity_decorator,
)
from .utils import action_handler

from apps.sale.documents import LoadedProductItem
from apps.sale.serializer import LoadedProductItemSerializer, LoadedProductItemSerializerPOST
from utils.CustomAPIView.api_view import CustomAPIView


@method_decorator(name='bulk_post_request', decorator=bulk_post_request_decorator)
@method_decorator(name='single_post_request', decorator=single_post_request_decorator)
@method_decorator(name='bulk_patch_request', decorator=bulk_patch_request_decorator)
@method_decorator(name='single_patch_request', decorator=single_patch_request_decorator)
@method_decorator(name='bulk_get', decorator=bulk_get_decorator)
@method_decorator(name='single_get', decorator=single_get_decorator)
@method_decorator(name='bulk_delete_request', decorator=bulk_delete_request_decorator)
@method_decorator(name='single_delete_request', decorator=single_delete_request_decorator)
@method_decorator(name='action_change_weight', decorator=action_change_weight_decorator)
@method_decorator(name='action_change_quantity', decorator=action_change_quantity_decorator)
class LoadedProductItemAPIView(CustomAPIView):
    """
    Comprehensive API for managing individual batch details of loaded products.

    Supports safe updates restricted by the parent loading workflow.
    """

    model = LoadedProductItem
    lookup_field = 'id'
    ordering_fields = '-id'  # Or use a creation field if available

    serializer_class = {
        'GET': LoadedProductItemSerializer,
        'POST': LoadedProductItemSerializerPOST,
        'PATCH': LoadedProductItemSerializer,
        'PERFORM_ACTION': {}
    }

    allowed_roles = {
        'GET': ['admin', 'warehouse_manager'],
        'POST': ['admin'],
        'PATCH': ['admin'],
        'DELETE': ['admin'],
    }

    elasticsearch_index_name = 'loaded_product_item'
    elasticsearch_fields = [
        "weight",
        "number",
        "loaded_product__product__product",
        "loaded_product__car__car__car",
    ]

    def get_queryset(self):
        return LoadedProductItem.objects()

    def _perform_action(self, request, slug=None, action_type: str = ''):
        user = request.user_payload.get('username', 'unknown')
        return action_handler(
            user=user,
            slug_id=slug,
            lookup_field=self.lookup_field,
            action_type=action_type,
            validated_data=request.data,
        )

    def action_change_weight(self, request, slug=None):
        """Update batch weight."""
        return self._perform_action(request, slug, 'change_weight')

    def action_change_quantity(self, request, slug=None):
        """Update batch quantity."""
        return self._perform_action(request, slug, 'change_quantity')