# api/v1/poultry_cutting_production/production_series/swagger_decorator.py
"""
Swagger decorators for all PoultryCuttingProductionSeries API endpoints.

Provides comprehensive documentation for CRUD and full workflow actions.
"""

from .conf import http_200, http_404, http_400
from .swagger import (
    StartFinishActionSwagger,
    ChangeProductOwnerSwagger,
)
from apps.poultry_cutting_production.serializers.poultry_cutting_product_series_serializer import (
    PoultryCuttingProductionSeriesSerializer,
    PoultryCuttingProductionSeriesSerializerPOST,
)
from utils.swagger_utils.custom_swagger_generator import custom_swagger_generator, action_swagger_documentation


# CRUD Decorators
bulk_post_request_decorator = custom_swagger_generator(
    serializer_class=PoultryCuttingProductionSeriesSerializerPOST, method='bulk_post', many=True
)
single_post_request_decorator = custom_swagger_generator(
    serializer_class=PoultryCuttingProductionSeriesSerializerPOST, method='single_post', many=False
)
bulk_patch_request_decorator = custom_swagger_generator(
    serializer_class=PoultryCuttingProductionSeriesSerializer, method='bulk_patch', many=True
)
single_patch_request_decorator = custom_swagger_generator(
    serializer_class=PoultryCuttingProductionSeriesSerializer, method='single_patch', many=False
)
bulk_get_decorator = custom_swagger_generator(
    serializer_class=PoultryCuttingProductionSeriesSerializer, method='bulk_get', many=True
)
single_get_decorator = custom_swagger_generator(
    serializer_class=PoultryCuttingProductionSeriesSerializer, method='single_get', many=False
)
bulk_delete_request_decorator = custom_swagger_generator(
    serializer_class=PoultryCuttingProductionSeriesSerializer, method='bulk_delete', many=True
)
single_delete_request_decorator = custom_swagger_generator(
    serializer_class=PoultryCuttingProductionSeriesSerializer, method='single_delete', many=False
)


# Workflow Actions
action_start_decorator = action_swagger_documentation(
    summaries="Start production series",
    action_name="start",
    description="Begin the poultry cutting production process (from pending to started)",
    serializer_class=StartFinishActionSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_finish_decorator = action_swagger_documentation(
    summaries="Finish production series",
    action_name="finish",
    description="Complete the production process (from started to finished)",
    serializer_class=StartFinishActionSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_restart_decorator = action_swagger_documentation(
    summaries="Restart production series",
    action_name="restart",
    description="Restart a mistakenly finished series (from finished back to started)",
    serializer_class=StartFinishActionSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

# Field Modification Action
action_change_product_owner_decorator = action_swagger_documentation(
    summaries="Change product owner",
    action_name="change_product_owner",
    description="Update the product owner/supplier (allowed in pending or started)",
    serializer_class=ChangeProductOwnerSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)