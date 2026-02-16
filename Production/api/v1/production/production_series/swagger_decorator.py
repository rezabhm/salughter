# api/v1/production/production_series/swagger_decorator.py
"""
Swagger decorators for all ProductionSeries API endpoints.
"""

from .conf import http_200, http_404, http_400
from .swagger import WorkflowActionSwagger, ChangeProductOwnerSwagger
from apps.production.serializers.production_series_serializer import (
    ProductionSeriesSerializer,
    ProductionSeriesSerializerPOST,
)
from utils.swagger_utils.custom_swagger_generator import custom_swagger_generator, action_swagger_documentation


# CRUD Decorators
bulk_post_request_decorator = custom_swagger_generator(
    serializer_class=ProductionSeriesSerializerPOST, method='bulk_post', many=True
)
single_post_request_decorator = custom_swagger_generator(
    serializer_class=ProductionSeriesSerializerPOST, method='single_post', many=False
)
bulk_patch_request_decorator = custom_swagger_generator(
    serializer_class=ProductionSeriesSerializer, method='bulk_patch', many=True
)
single_patch_request_decorator = custom_swagger_generator(
    serializer_class=ProductionSeriesSerializer, method='single_patch', many=False
)
bulk_get_decorator = custom_swagger_generator(
    serializer_class=ProductionSeriesSerializer, method='bulk_get', many=True
)
single_get_decorator = custom_swagger_generator(
    serializer_class=ProductionSeriesSerializer, method='single_get', many=False
)
bulk_delete_request_decorator = custom_swagger_generator(
    serializer_class=ProductionSeriesSerializer, method='bulk_delete', many=True
)
single_delete_request_decorator = custom_swagger_generator(
    serializer_class=ProductionSeriesSerializer, method='single_delete', many=False
)


# Workflow Actions
action_start_decorator = action_swagger_documentation(
    summaries="Start production series",
    action_name="start",
    description="Begin the production process (from pending to started)",
    serializer_class=WorkflowActionSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_finish_decorator = action_swagger_documentation(
    summaries="Finish production series",
    action_name="finish",
    description="Complete the production process (from started to finished)",
    serializer_class=WorkflowActionSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_restart_decorator = action_swagger_documentation(
    summaries="Restart production series",
    action_name="restart",
    description="Restart a mistakenly finished series (from finished back to started)",
    serializer_class=WorkflowActionSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

# Field Modification
action_change_product_owner_decorator = action_swagger_documentation(
    summaries="Change product owner",
    action_name="change_product_owner",
    description="Update product owner/supplier before or during production",
    serializer_class=ChangeProductOwnerSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)