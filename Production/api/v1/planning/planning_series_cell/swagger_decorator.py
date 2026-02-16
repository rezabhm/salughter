# api/v1/planning/planning_series_cell/swagger_decorator.py
"""
Swagger decorators for all PlanningSeriesCell API endpoints.

Includes standard CRUD and field modification actions with detailed documentation.
"""

from api.v1.planning.planning_series_cell.conf import http_200, http_404, http_400
from api.v1.planning.planning_series_cell.swagger import (
    ChangePrioritySwagger,
    ChangeImportTypeSwagger,
    ChangeImportIdSwagger,
)
from apps.planning.serializers import PlanningSeriesCellSerializer, PlanningSeriesCellSerializerPOST
from utils.swagger_utils.custom_swagger_generator import custom_swagger_generator, action_swagger_documentation


# CRUD Decorators
bulk_post_request_decorator = custom_swagger_generator(
    serializer_class=PlanningSeriesCellSerializerPOST, method='bulk_post', many=True
)
single_post_request_decorator = custom_swagger_generator(
    serializer_class=PlanningSeriesCellSerializerPOST, method='single_post', many=False
)
bulk_patch_request_decorator = custom_swagger_generator(
    serializer_class=PlanningSeriesCellSerializer, method='bulk_patch', many=True
)
single_patch_request_decorator = custom_swagger_generator(
    serializer_class=PlanningSeriesCellSerializer, method='single_patch', many=False
)
bulk_get_decorator = custom_swagger_generator(
    serializer_class=PlanningSeriesCellSerializer, method='bulk_get', many=True
)
single_get_decorator = custom_swagger_generator(
    serializer_class=PlanningSeriesCellSerializer, method='single_get', many=False
)
bulk_delete_request_decorator = custom_swagger_generator(
    serializer_class=PlanningSeriesCellSerializer, method='bulk_delete', many=True
)
single_delete_request_decorator = custom_swagger_generator(
    serializer_class=PlanningSeriesCellSerializer, method='single_delete', many=False
)


# Field Modification Actions
action_change_priority_decorator = action_swagger_documentation(
    summaries="Change cell priority",
    action_name="change_priority",
    description="Update scheduling priority (lower number = higher urgency)",
    serializer_class=ChangePrioritySwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_change_import_type_decorator = action_swagger_documentation(
    summaries="Change import type",
    action_name="change_import_type",
    description="Update the source/type classification of the task",
    serializer_class=ChangeImportTypeSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_change_import_id_decorator = action_swagger_documentation(
    summaries="Change external reference",
    action_name="change_import_id",
    description="Update the linked external document/reference ID",
    serializer_class=ChangeImportIdSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)