# api/v1/sale/truck_loading/swagger_decorator.py
"""
Swagger decorators for all TruckLoading API endpoints.

Provides professional documentation for CRUD and workflow actions.
"""

from api.v1.sale.truck_loading.conf import http_200, http_404, http_400
from api.v1.sale.truck_loading.swagger import (
    FirstWeightingSwagger, LastWeightingSwagger, ExitSwagger,
    CancelSwagger, ChangeCarSwagger, ChangeBuyerSwagger
)
from apps.sale.serializer import TruckLoadingSerializer, TruckLoadingSerializerPOST
from utils.swagger_utils.custom_swagger_generator import custom_swagger_generator, action_swagger_documentation


# CRUD Decorators
bulk_post_request_decorator = custom_swagger_generator(
    serializer_class=TruckLoadingSerializerPOST, method='bulk_post', many=True
)
single_post_request_decorator = custom_swagger_generator(
    serializer_class=TruckLoadingSerializerPOST, method='single_post', many=False
)
bulk_patch_request_decorator = custom_swagger_generator(
    serializer_class=TruckLoadingSerializer, method='bulk_patch', many=True
)
single_patch_request_decorator = custom_swagger_generator(
    serializer_class=TruckLoadingSerializer, method='single_patch', many=False
)
bulk_get_decorator = custom_swagger_generator(
    serializer_class=TruckLoadingSerializer, method='bulk_get', many=True
)
single_get_decorator = custom_swagger_generator(
    serializer_class=TruckLoadingSerializer, method='single_get', many=False
)
bulk_delete_request_decorator = custom_swagger_generator(
    serializer_class=TruckLoadingSerializer, method='bulk_delete', many=True
)
single_delete_request_decorator = custom_swagger_generator(
    serializer_class=TruckLoadingSerializer, method='single_delete', many=False
)


# Workflow Actions
action_first_weighting_decorator = action_swagger_documentation(
    summaries="Perform first weighing",
    action_name="first_weighting",
    description="Record initial truck weight and advance to first_weighting level",
    serializer_class=FirstWeightingSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_last_weighting_decorator = action_swagger_documentation(
    summaries="Perform final weighing",
    action_name="last_weighting",
    description="Record loaded truck weight and advance to last_weighting level",
    serializer_class=LastWeightingSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_exit_decorator = action_swagger_documentation(
    summaries="Complete exit",
    action_name="exit",
    description="Mark truck as exited with timestamp and finalize process",
    serializer_class=ExitSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_cancel_decorator = action_swagger_documentation(
    summaries="Cancel loading process",
    action_name="cancel",
    description="Cancel the entire loading operation at allowed stages",
    serializer_class=CancelSwagger,
    res={"200": http_200, "404": http_404},
)

# Field Modification Actions
action_change_car_decorator = action_swagger_documentation(
    summaries="Change assigned truck",
    action_name="change_car",
    description="Update vehicle assignment (only allowed at entrance)",
    serializer_class=ChangeCarSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_change_buyer_decorator = action_swagger_documentation(
    summaries="Change buyer",
    action_name="change_buyer",
    description="Update buyer information (allowed before final weighing)",
    serializer_class=ChangeBuyerSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)