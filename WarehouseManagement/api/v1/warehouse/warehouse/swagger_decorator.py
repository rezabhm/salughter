# api/v1/warehouse/warehouse/swagger_decorator.py
"""
Swagger decorators for all Warehouse API endpoints.
"""

from api.v1.warehouse.warehouse.conf import http_200, http_404, http_400
from api.v1.warehouse.warehouse.swagger import (
    ToggleActivationSwagger,
    ChangeNameSwagger,
    ChangeDescriptionSwagger,
    ChangeTypeSwagger,
)
from apps.warehouse.serializer import WarehouseSerializer, WarehouseSerializerPOST
from utils.swagger_utils.custom_swagger_generator import custom_swagger_generator, action_swagger_documentation


# CRUD Decorators
bulk_post_request_decorator = custom_swagger_generator(
    serializer_class=WarehouseSerializerPOST, method='bulk_post', many=True
)
single_post_request_decorator = custom_swagger_generator(
    serializer_class=WarehouseSerializerPOST, method='single_post', many=False
)
bulk_patch_request_decorator = custom_swagger_generator(
    serializer_class=WarehouseSerializer, method='bulk_patch', many=True
)
single_patch_request_decorator = custom_swagger_generator(
    serializer_class=WarehouseSerializer, method='single_patch', many=False
)
bulk_get_decorator = custom_swagger_generator(
    serializer_class=WarehouseSerializer, method='bulk_get', many=True
)
single_get_decorator = custom_swagger_generator(
    serializer_class=WarehouseSerializer, method='single_get', many=False
)
bulk_delete_request_decorator = custom_swagger_generator(
    serializer_class=WarehouseSerializer, method='bulk_delete', many=True
)
single_delete_request_decorator = custom_swagger_generator(
    serializer_class=WarehouseSerializer, method='single_delete', many=False
)


# Management Actions
action_toggle_activation_decorator = action_swagger_documentation(
    summaries="Toggle warehouse activation",
    action_name="toggle_activation",
    description="Activate or deactivate the warehouse (prevents new transactions when inactive)",
    serializer_class=ToggleActivationSwagger,
    res={"200": http_200, "404": http_404},
)

action_change_name_decorator = action_swagger_documentation(
    summaries="Change warehouse name",
    action_name="change_name",
    description="Update warehouse name (must remain unique)",
    serializer_class=ChangeNameSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_change_description_decorator = action_swagger_documentation(
    summaries="Change description",
    action_name="change_description",
    description="Update warehouse description/notes",
    serializer_class=ChangeDescriptionSwagger,
    res={"200": http_200, "404": http_404},
)

action_change_type_decorator = action_swagger_documentation(
    summaries="Change warehouse type",
    action_name="change_type",
    description="Switch between production and storage warehouse",
    serializer_class=ChangeTypeSwagger,
    res={"200": http_200, "404": http_404},
)