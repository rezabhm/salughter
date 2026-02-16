# api/v1/sale/loaded_product_item/swagger_decorator.py
"""
Swagger decorators for all LoadedProductItem API endpoints.

Includes CRUD operations and controlled field modifications.
"""

from .conf import http_200, http_404, http_400
from .swagger import ChangeWeightSwagger, ChangeQuantitySwagger
from apps.sale.serializer import LoadedProductItemSerializer, LoadedProductItemSerializerPOST
from utils.swagger_utils.custom_swagger_generator import custom_swagger_generator, action_swagger_documentation


# CRUD Decorators
bulk_post_request_decorator = custom_swagger_generator(
    serializer_class=LoadedProductItemSerializerPOST, method='bulk_post', many=True
)
single_post_request_decorator = custom_swagger_generator(
    serializer_class=LoadedProductItemSerializerPOST, method='single_post', many=False
)
bulk_patch_request_decorator = custom_swagger_generator(
    serializer_class=LoadedProductItemSerializer, method='bulk_patch', many=True
)
single_patch_request_decorator = custom_swagger_generator(
    serializer_class=LoadedProductItemSerializer, method='single_patch', many=False
)
bulk_get_decorator = custom_swagger_generator(
    serializer_class=LoadedProductItemSerializer, method='bulk_get', many=True
)
single_get_decorator = custom_swagger_generator(
    serializer_class=LoadedProductItemSerializer, method='single_get', many=False
)
bulk_delete_request_decorator = custom_swagger_generator(
    serializer_class=LoadedProductItemSerializer, method='bulk_delete', many=True
)
single_delete_request_decorator = custom_swagger_generator(
    serializer_class=LoadedProductItemSerializer, method='single_delete', many=False
)


# Custom Modification Actions
action_change_weight_decorator = action_swagger_documentation(
    summaries="Change item weight",
    action_name="change_weight",
    description="Update the weight of this batch (allowed before final weighing)",
    serializer_class=ChangeWeightSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_change_quantity_decorator = action_swagger_documentation(
    summaries="Change item quantity",
    action_name="change_quantity",
    description="Update the number of units in this batch (allowed before final weighing)",
    serializer_class=ChangeQuantitySwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)