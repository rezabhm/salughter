# api/v1/planning/planning_series/swagger_decorator.py
"""
Swagger decorators for all PlanningSeries API endpoints.

Provides professional documentation for CRUD and workflow actions.
"""

from api.v1.planning.planning_series.conf import http_200, http_404, http_400
from api.v1.planning.planning_series.swagger import FinishedActionSwagger
from apps.planning.serializers import PlanningSeriesSerializer, PlanningSeriesSerializerPOST
from utils.swagger_utils.custom_swagger_generator import custom_swagger_generator, action_swagger_documentation


# CRUD Decorators
bulk_post_request_decorator = custom_swagger_generator(
    serializer_class=PlanningSeriesSerializerPOST, method='bulk_post', many=True
)
single_post_request_decorator = custom_swagger_generator(
    serializer_class=PlanningSeriesSerializerPOST, method='single_post', many=False
)
bulk_patch_request_decorator = custom_swagger_generator(
    serializer_class=PlanningSeriesSerializer, method='bulk_patch', many=True
)
single_patch_request_decorator = custom_swagger_generator(
    serializer_class=PlanningSeriesSerializer, method='single_patch', many=False
)
bulk_get_decorator = custom_swagger_generator(
    serializer_class=PlanningSeriesSerializer, method='bulk_get', many=True
)
single_get_decorator = custom_swagger_generator(
    serializer_class=PlanningSeriesSerializer, method='single_get', many=False
)
bulk_delete_request_decorator = custom_swagger_generator(
    serializer_class=PlanningSeriesSerializer, method='bulk_delete', many=True
)
single_delete_request_decorator = custom_swagger_generator(
    serializer_class=PlanningSeriesSerializer, method='single_delete', many=False
)


# Workflow Action
action_finished_decorator = action_swagger_documentation(
    summaries="Mark series as finished",
    action_name="finished",
    description="Complete the planning series and prevent further modifications",
    serializer_class=FinishedActionSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)