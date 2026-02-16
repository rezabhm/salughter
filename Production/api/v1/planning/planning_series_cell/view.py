# api/v1/planning/planning_series_cell/views.py
"""
API endpoint for managing PlanningSeriesCell documents.

Provides full CRUD operations and granular field modifications
for priority, import type, and external reference.
"""

from django.utils.decorators import method_decorator

from api.v1.planning.planning_series_cell.swagger_decorator import (
    bulk_post_request_decorator,
    single_post_request_decorator,
    bulk_patch_request_decorator,
    single_patch_request_decorator,
    bulk_get_decorator,
    single_get_decorator,
    bulk_delete_request_decorator,
    single_delete_request_decorator,
    action_change_priority_decorator,
    action_change_import_type_decorator,
    action_change_import_id_decorator,
)
from api.v1.planning.planning_series_cell.utils import action_handler

from apps.planning.documents import PlanningSeriesCell
from apps.planning.serializers import PlanningSeriesCellSerializer, PlanningSeriesCellSerializerPOST
from utils.CustomAPIView.api_view import CustomAPIView


@method_decorator(name='bulk_post_request', decorator=bulk_post_request_decorator)
@method_decorator(name='single_post_request', decorator=single_post_request_decorator)
@method_decorator(name='bulk_patch_request', decorator=bulk_patch_request_decorator)
@method_decorator(name='single_patch_request', decorator=single_patch_request_decorator)
@method_decorator(name='bulk_get', decorator=bulk_get_decorator)
@method_decorator(name='single_get', decorator=single_get_decorator)
@method_decorator(name='bulk_delete_request', decorator=bulk_delete_request_decorator)
@method_decorator(name='single_delete_request', decorator=single_delete_request_decorator)
@method_decorator(name='action_change_priority', decorator=action_change_priority_decorator)
@method_decorator(name='action_change_import_type', decorator=action_change_import_type_decorator)
@method_decorator(name='action_change_import_id', decorator=action_change_import_id_decorator)
class PlanningSeriesCellAPIView(CustomAPIView):
    """
    Comprehensive API for managing individual planning task cells.

    Supports CRUD and safe field updates for scheduling flexibility.
    """

    model = PlanningSeriesCell
    lookup_field = 'id'
    ordering_fields = 'priority'  # Lower number = higher priority

    serializer_class = {
        'GET': PlanningSeriesCellSerializer,
        'POST': PlanningSeriesCellSerializerPOST,
        'PATCH': PlanningSeriesCellSerializer,
        'PERFORM_ACTION': {}
    }

    allowed_roles = {
        'GET': ['admin', 'planner'],
        'POST': ['admin'],
        'PATCH': ['admin'],
        'DELETE': ['admin'],
        'PERFORM_ACTION': ['admin', 'planner'],
    }

    elasticsearch_index_name = 'planning_series_cell'
    elasticsearch_fields = [
        "priority",
        "import_type",
        "import_id",
    ]

    def get_queryset(self):
        return PlanningSeriesCell.objects().order_by(self.ordering_fields)

    def _perform_action(self, request, slug=None, action_type: str = ''):
        user = request.user_payload.get('username', 'unknown')
        return action_handler(
            user=user,
            slug_id=slug,
            lookup_field=self.lookup_field,
            action_type=action_type,
            validated_data=request.data,
        )

    def action_change_priority(self, request, slug=None):
        """Update task priority."""
        return self._perform_action(request, slug, 'change_priority')

    def action_change_import_type(self, request, slug=None):
        """Update import/source type."""
        return self._perform_action(request, slug, 'change_import_type')

    def action_change_import_id(self, request, slug=None):
        """Update external reference ID."""
        return self._perform_action(request, slug, 'change_import_id')