# api/v1/production/export_product/swagger_decorator.py
"""
Swagger decorators for all ExportProduct API endpoints.
"""

from .conf import http_200, http_404, http_400
from .swagger import (
    VerifyActionSwagger,
    ChangeReceiverUnitSwagger,
    ChangeProductSwagger,
    ChangeProductInformationSwagger,
)
from apps.production.serializers.export_product_serializer import (
    ExportProductSerializer,
    ExportProductSerializerPOST,
)
from utils.swagger_utils.custom_swagger_generator import custom_swagger_generator, action_swagger_documentation


# CRUD Decorators
bulk_post_request_decorator = custom_swagger_generator(
    serializer_class=ExportProductSerializerPOST, method='bulk_post', many=True
)
single_post_request_decorator = custom_swagger_generator(
    serializer_class=ExportProductSerializerPOST, method='single_post', many=False
)
bulk_patch_request_decorator = custom_swagger_generator(
    serializer_class=ExportProductSerializer, method='bulk_patch', many=True
)
single_patch_request_decorator = custom_swagger_generator(
    serializer_class=ExportProductSerializer, method='single_patch', many=False
)
bulk_get_decorator = custom_swagger_generator(
    serializer_class=ExportProductSerializer, method='bulk_get', many=True
)
single_get_decorator = custom_swagger_generator(
    serializer_class=ExportProductSerializer, method='single_get', many=False
)
bulk_delete_request_decorator = custom_swagger_generator(
    serializer_class=ExportProductSerializer, method='bulk_delete', many=True
)
single_delete_request_decorator = custom_swagger_generator(
    serializer_class=ExportProductSerializer, method='single_delete', many=False
)


# Workflow & Field Actions
action_verify_decorator = action_swagger_documentation(
    summaries="Verify/Unverify export product",
    action_name="verify",
    description="Mark the export as verified (or unverified) by receiver unit",
    serializer_class=VerifyActionSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_change_receiver_unit_decorator = action_swagger_documentation(
    summaries="Change receiver unit",
    action_name="change_receiver_unit",
    description="Update the delivery unit before verification",
    serializer_class=ChangeReceiverUnitSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_change_product_decorator = action_swagger_documentation(
    summaries="Change product code/name",
    action_name="change_product",
    description="Update product identifier before verification",
    serializer_class=ChangeProductSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_change_product_information_decorator = action_swagger_documentation(
    summaries="Change product quantity/weight",
    action_name="change_product_information",
    description="Update weight and number before verification",
    serializer_class=ChangeProductInformationSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)