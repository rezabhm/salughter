# api/v1/warehouse/inventory/swagger_decorator.py
"""
Swagger decorators for all Inventory API endpoints.
"""

from .conf import http_200, http_404, http_400
from .swagger import (
    AdjustQuantitySwagger,
    TransferStockSwagger,
    ExpireStockSwagger,
    RepackStockSwagger,
)
from apps.warehouse.serializer import InventorySerializer, InventorySerializerPOST
from utils.swagger_utils.custom_swagger_generator import custom_swagger_generator, action_swagger_documentation


# CRUD Decorators
bulk_post_request_decorator = custom_swagger_generator(
    serializer_class=InventorySerializerPOST, method='bulk_post', many=True
)
single_post_request_decorator = custom_swagger_generator(
    serializer_class=InventorySerializerPOST, method='single_post', many=False
)
bulk_patch_request_decorator = custom_swagger_generator(
    serializer_class=InventorySerializer, method='bulk_patch', many=True
)
single_patch_request_decorator = custom_swagger_generator(
    serializer_class=InventorySerializer, method='single_patch', many=False
)
bulk_get_decorator = custom_swagger_generator(
    serializer_class=InventorySerializer, method='bulk_get', many=True
)
single_get_decorator = custom_swagger_generator(
    serializer_class=InventorySerializer, method='single_get', many=False
)
bulk_delete_request_decorator = custom_swagger_generator(
    serializer_class=InventorySerializer, method='bulk_delete', many=True
)
single_delete_request_decorator = custom_swagger_generator(
    serializer_class=InventorySerializer, method='single_delete', many=False
)


# Stock Management Actions
action_adjust_quantity_decorator = action_swagger_documentation(
    summaries="Adjust stock quantity",
    action_name="adjust_quantity",
    description="Increase, decrease, or set stock level with audit reason",
    serializer_class=AdjustQuantitySwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_transfer_decorator = action_swagger_documentation(
    summaries="Transfer stock",
    action_name="transfer",
    description="Move inventory to another warehouse",
    serializer_class=TransferStockSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_expire_decorator = action_swagger_documentation(
    summaries="Mark as expired",
    action_name="expire",
    description="Flag stock as expired (for perishable goods)",
    serializer_class=ExpireStockSwagger,
    res={"200": http_200, "404": http_404},
)

action_repack_decorator = action_swagger_documentation(
    summaries="Mark for repackaging",
    action_name="repack",
    description="Indicate stock needs repackaging",
    serializer_class=RepackStockSwagger,
    res={"200": http_200, "404": http_404},
)