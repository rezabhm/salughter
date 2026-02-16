# api/v1/planning/planning_series/views.py
"""
API endpoint for managing PlanningSeries documents.

Provides full CRUD operations and workflow completion action
with strict status-based validation.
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
    action_finished_decorator,
)
from .utils import action_handler

from apps.planning.documents import PlanningSeries
from apps.planning.serializers import PlanningSeriesSerializer, PlanningSeriesSerializerPOST
from utils.CustomAPIView.api_view import CustomAPIView


@method_decorator(name='bulk_post_request', decorator=bulk_post_request_decorator)
@method_decorator(name='single_post_request', decorator=single_post_request_decorator)
@method_decorator(name='bulk_patch_request', decorator=bulk_patch_request_decorator)
@method_decorator(name='single_patch_request', decorator=single_patch_request_decorator)
@method_decorator(name='bulk_get', decorator=bulk_get_decorator)
@method_decorator(name='single_get', decorator=single_get_decorator)
@method_decorator(name='bulk_delete_request', decorator=bulk_delete_request_decorator)
@method_decorator(name='single_delete_request', decorator=single_delete_request_decorator)
@method_decorator(name='action_finished', decorator=action_finished_decorator)
class PlanningSeriesAPIView(CustomAPIView):
    """
    Comprehensive API for managing production planning series.

    Supports CRUD and safe completion action to finalize planning.
    """

    model = PlanningSeries
    lookup_field = 'id'
    ordering_fields = '-create__date'

    serializer_class = {
        'GET': PlanningSeriesSerializer,
        'POST': PlanningSeriesSerializerPOST,
        'PATCH': PlanningSeriesSerializer,
        'PERFORM_ACTION': {}
    }

    allowed_roles = {
        'GET': ['admin', 'planner'],
        'POST': ['admin'],
        'PATCH': ['admin'],
        'DELETE': ['admin'],
        'PERFORM_ACTION': ['admin', 'planner'],
    }

    elasticsearch_index_name = 'planning_series'
    elasticsearch_fields = [
        "is_finished",
        # Add more if needed, e.g., linked cells
    ]

    def get_queryset(self):
        return PlanningSeries.objects().order_by(self.ordering_fields)

    def _perform_action(self, request, slug=None, action_type: str = ''):
        user = request.user_payload.get('username', 'unknown')
        return action_handler(
            user=user,
            slug_id=slug,
            lookup_field=self.lookup_field,
            action_type=action_type,
            validated_data=request.data,
        )

    def action_finished(self, request, slug=None):
        """Finalize the planning series."""
        return self._perform_action(request, slug, 'finished')