# api/v1/orders/order_item/swagger_decorator.py
"""
Swagger decorators for all OrderItem API endpoints.

Includes standard CRUD and field modification actions with professional documentation.
"""

from .conf import http_200, http_404, http_400
from .swagger import (
    ChangeProductSwagger,
    ChangeQuantitySwagger,
    ChangeWeightSwagger,
)
from apps.order.serializer import OrderItemSerializer, OrderItemSerializerPOST
from utils.swagger_utils.custom_swagger_generator import custom_swagger_generator, action_swagger_documentation


# CRUD Decorators
bulk_post_request_decorator = custom_swagger_generator(
    serializer_class=OrderItemSerializerPOST, method='bulk_post', many=True
)
single_post_request_decorator = custom_swagger_generator(
    serializer_class=OrderItemSerializerPOST, method='single_post', many=False
)
bulk_patch_request_decorator = custom_swagger_generator(
    serializer_class=OrderItemSerializer, method='bulk_patch', many=True
)
single_patch_request_decorator = custom_swagger_generator(
    serializer_class=OrderItemSerializer, method='single_patch', many=False
)
bulk_get_decorator = custom_swagger_generator(
    serializer_class=OrderItemSerializer, method='bulk_get', many=True
)
single_get_decorator = custom_swagger_generator(
    serializer_class=OrderItemSerializer, method='single_get', many=False
)
bulk_delete_request_decorator = custom_swagger_generator(
    serializer_class=OrderItemSerializer, method='bulk_delete', many=True
)
single_delete_request_decorator = custom_swagger_generator(
    serializer_class=OrderItemSerializer, method='single_delete', many=False
)


# Custom Field Modification Actions
action_change_product_decorator = action_swagger_documentation(
    summaries="Change product name",
    action_name="change_product",
    description="Update the product name/description of this order item",
    serializer_class=ChangeProductSwagger,
    res={"200": http_200, "404": http_404},
)

action_change_quantity_decorator = action_swagger_documentation(
    summaries="Change quantity",
    action_name="change_quantity",
    description="Update the number of units for this item",
    serializer_class=ChangeQuantitySwagger,
    res={"200": http_200, "404": http_404},
)

action_change_weight_decorator = action_swagger_documentation(
    summaries="Change weight",
    action_name="change_weight",
    description="Update the weight per unit for this item",
    serializer_class=ChangeWeightSwagger,
    res={"200": http_200, "404": http_404},
)