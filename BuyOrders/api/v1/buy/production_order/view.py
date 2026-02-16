# api/v1/buy/production_order/views.py

"""
API View for ProductionOrder management.

Provides standard CRUD operations via CustomAPIView and custom workflow actions
(verification, receiving, completion, field changes, etc.) with comprehensive
Swagger documentation and role-based access control.
"""

from django.utils.decorators import method_decorator

from api.v1.buy.production_order.swagger_decorator import *
from api.v1.buy.production_order.utils import action_handler

from apps.buy.documents import ProductionOrder
from apps.buy.serializer import ProductionOrderSerializer, ProductionOrderSerializerPOST
from utils.CustomAPIView.api_view import CustomAPIView


@method_decorator(name='bulk_post_request', decorator=bulk_post_request_decorator)
@method_decorator(name='single_post_request', decorator=single_post_request_decorator)
@method_decorator(name='bulk_patch_request', decorator=bulk_patch_request_decorator)
@method_decorator(name='single_patch_request', decorator=single_patch_request_decorator)
@method_decorator(name='bulk_get', decorator=bulk_get_decorator)
@method_decorator(name='single_get', decorator=single_get_decorator)
@method_decorator(name='bulk_delete_request', decorator=bulk_delete_request_decorator)
@method_decorator(name='single_delete_request', decorator=single_delete_request_decorator)
@method_decorator(name='action_verified', decorator=action_verified_decorator)
@method_decorator(name='action_received', decorator=action_received_decorator)
@method_decorator(name='action_finished', decorator=action_finished_decorator)
@method_decorator(name='action_done', decorator=action_done_decorator)
@method_decorator(name='action_cancelled', decorator=action_cancelled_decorator)
@method_decorator(name='action_change_car', decorator=action_change_car_decorator)
@method_decorator(name='action_change_order_information', decorator=action_change_order_information_decorator)
@method_decorator(name='action_change_required', decorator=action_change_required_decorator)
@method_decorator(name='action_change_weight', decorator=action_change_weight_decorator)
@method_decorator(name='action_change_quality', decorator=action_change_quality_decorator)
@method_decorator(name='action_change_price', decorator=action_change_price_decorator)
class ProductionOrderAPIView(CustomAPIView):
    """
    Custom API view handling all operations on ProductionOrder documents.

    Inherits common CRUD behavior from CustomAPIView and extends it with
    workflow-specific actions.
    """

    model = ProductionOrder
    lookup_field = 'id'
    ordering_fields = '-create__date'

    serializer_class = {
        'GET': ProductionOrderSerializer,
        'POST': ProductionOrderSerializerPOST,
        'PATCH': ProductionOrderSerializer,
        'PERFORM_ACTION': {}
    }

    allowed_roles = {
        'GET': ['admin'],
        'POST': ['admin'],
        'PATCH': ['admin'],
        'DELETE': ['admin'],
    }

    elasticsearch_index_name = 'production_order'
    elasticsearch_fields = ["car", "driver", "agriculture", "product", "product_owner"]

    def get_queryset(self):
        """Return the base queryset for ProductionOrder objects."""
        return ProductionOrder.objects()

    def _perform_action(self, request, slug=None, action_type: str = ''):
        """
        Centralized method to execute any custom workflow action.

        Extracts the username and delegates processing to the action_handler utility.

        Args:
            request: Django REST Framework request object.
            slug (str, optional): ID of the target ProductionOrder.
            action_type (str): Type of action to perform (e.g., 'verified', 'change_car').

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

    # Workflow status actions
    def action_verified(self, request, slug=None):
        """Mark the production order as verified or unverified."""
        return self._perform_action(request, slug, 'verified')

    def action_received(self, request, slug=None):
        """Mark the production order as received or unreceived."""
        return self._perform_action(request, slug, 'received')

    def action_finished(self, request, slug=None):
        """Mark the production order as finished or unfinished."""
        return self._perform_action(request, slug, 'finished')

    def action_done(self, request, slug=None):
        """Complete the production order and update final weight, quality, and price."""
        return self._perform_action(request, slug, 'done')

    def action_cancelled(self, request, slug=None):
        """Cancel the production order."""
        return self._perform_action(request, slug, 'cancelled')

    # Field modification actions
    def action_change_car(self, request, slug=None):
        """Update the assigned car (allowed only before verification)."""
        return self._perform_action(request, slug, 'change_car')

    def action_change_order_information(self, request, slug=None):
        """Update order product information (allowed only before verification)."""
        return self._perform_action(request, slug, 'change_order_information')

    def action_change_required(self, request, slug=None):
        """Modify required weight and/or number (allowed before receiving)."""
        return self._perform_action(request, slug, 'change_required')

    def action_change_weight(self, request, slug=None):
        """Update actual received weight (allowed near completion)."""
        return self._perform_action(request, slug, 'change_weight')

    def action_change_quality(self, request, slug=None):
        """Update quality assessment (allowed near completion)."""
        return self._perform_action(request, slug, 'change_quality')

    def action_change_price(self, request, slug=None):
        """Update final pricing information (allowed only after completion)."""
        return self._perform_action(request, slug, 'change_price')