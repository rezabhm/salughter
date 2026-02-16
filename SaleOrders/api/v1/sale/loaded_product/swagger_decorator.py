# api/v1/sale/loaded_product/swagger_decorator.py
"""
Swagger decorators for all LoadedProduct API endpoints.

Includes standard CRUD and field modification actions with detailed documentation.
"""

from .conf import http_200, http_404, http_400
from api.v1.sale.loaded_product.swagger import (
    ChangeProductSwagger,
    ChangePriceSwagger,
    ChangePricingBasisSwagger,
    ChangeCarSwagger,
)
from apps.sale.serializer import LoadedProductSerializer, LoadedProductSerializerPOST
from utils.swagger_utils.custom_swagger_generator import custom_swagger_generator, action_swagger_documentation


# CRUD Decorators
bulk_post_request_decorator = custom_swagger_generator(
    serializer_class=LoadedProductSerializerPOST, method='bulk_post', many=True
)
single_post_request_decorator = custom_swagger_generator(
    serializer_class=LoadedProductSerializerPOST, method='single_post', many=False
)
bulk_patch_request_decorator = custom_swagger_generator(
    serializer_class=LoadedProductSerializer, method='bulk_patch', many=True
)
single_patch_request_decorator = custom_swagger_generator(
    serializer_class=LoadedProductSerializer, method='single_patch', many=False
)
bulk_get_decorator = custom_swagger_generator(
    serializer_class=LoadedProductSerializer, method='bulk_get', many=True
)
single_get_decorator = custom_swagger_generator(
    serializer_class=LoadedProductSerializer, method='single_get', many=False
)
bulk_delete_request_decorator = custom_swagger_generator(
    serializer_class=LoadedProductSerializer, method='bulk_delete', many=True
)
single_delete_request_decorator = custom_swagger_generator(
    serializer_class=LoadedProductSerializer, method='single_delete', many=False
)


# Custom Modification Actions
action_change_product_decorator = action_swagger_documentation(
    summaries="Change loaded product",
    action_name="change_product",
    description="Update the product being loaded (allowed before first weighing)",
    serializer_class=ChangeProductSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_change_price_decorator = action_swagger_documentation(
    summaries="Change unit price",
    action_name="change_price",
    description="Update the price per unit (allowed before first weighing)",
    serializer_class=ChangePriceSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_change_pricing_basis_decorator = action_swagger_documentation(
    summaries="Change pricing basis",
    action_name="change_pricing_basis",
    description="Switch between weight-based and count-based pricing",
    serializer_class=ChangePricingBasisSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_change_car_decorator = action_swagger_documentation(
    summaries="Change assigned truck",
    action_name="change_car",
    description="Reassign to a different TruckLoading (only at entrance)",
    serializer_class=ChangeCarSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)