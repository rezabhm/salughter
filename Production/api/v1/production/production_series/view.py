# api/v1/production/production_series/views.py
"""
API endpoint for managing ProductionSeries documents.

Provides full CRUD operations and complete workflow actions
(start, finish, restart) with product owner modification.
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
    action_start_decorator,
    action_finish_decorator,
    action_restart_decorator,
    action_change_product_owner_decorator,
)
from .utils import action_handler

from apps.production.documents import ProductionSeries
from apps.production.serializers.production_series_serializer import (
    ProductionSeriesSerializer,
    ProductionSeriesSerializerPOST,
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
@method_decorator(name='action_start', decorator=action_start_decorator)
@method_decorator(name='action_finish', decorator=action_finish_decorator)
@method_decorator(name='action_restart', decorator=action_restart_decorator)
@method_decorator(name='action_change_product_owner', decorator=action_change_product_owner_decorator)
class ProductionSeriesAPIView(CustomAPIView):
    """
    Comprehensive API for managing production series lifecycle.

    Supports full workflow transitions and safe field updates.
    """

    model = ProductionSeries
    lookup_field = 'id'
    ordering_fields = '-create__date'

    serializer_class = {
        'GET': ProductionSeriesSerializer,
        'POST': ProductionSeriesSerializerPOST,
        'PATCH': ProductionSeriesSerializer,
        'PERFORM_ACTION': {}
    }

    allowed_roles = {
        'GET': ['admin', 'production_manager'],
        'POST': ['admin'],
        'PATCH': ['admin'],
        'DELETE': ['admin'],
        'PERFORM_ACTION': ['admin', 'production_manager'],
    }

    elasticsearch_index_name = 'production_series'
    elasticsearch_fields = [
        "product_owner",
        "status",
        "start__date",
        "finish__date",
    ]

    def get_queryset(self):
        return ProductionSeries.objects().order_by(self.ordering_fields)

    def _perform_action(self, request, slug=None, action_type: str = ''):
        user = request.user_payload.get('username', 'unknown')
        return action_handler(
            user=user,
            slug_id=slug,
            lookup_field=self.lookup_field,
            action_type=action_type,
            validated_data=request.data,
        )

    def action_start(self, request, slug=None):
        """Start the production series."""
        return self._perform_action(request, slug, 'start')

    def action_finish(self, request, slug=None):
        """Finish the production series."""
        return self._perform_action(request, slug, 'finish')

    def action_restart(self, request, slug=None):
        """Restart a finished series."""
        return self._perform_action(request, slug, 'restart')

    def action_change_product_owner(self, request, slug=None):
        """Update product owner."""
        return self._perform_action(request, slug, 'change_product_owner')