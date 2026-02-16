# api/v1/production/return_product/swagger_decorator.py
"""
Swagger decorators for all ReturnProduct API endpoints.
"""

from .conf import http_200, http_404, http_400
from .swagger import (
    VerifyActionSwagger,
    ChangeReturnTypeSwagger,
    ChangeReceiverUnitSwagger,
    ChangeUsefulStatusSwagger,
    ChangeRepackStatusSwagger,
)
from apps.production.serializers.return_product_serializer import (
    ReturnProductSerializer,
    ReturnProductSerializerPOST,
)
from utils.swagger_utils.custom_swagger_generator import custom_swagger_generator, action_swagger_documentation


# CRUD Decorators
bulk_post_request_decorator = custom_swagger_generator(
    serializer_class=ReturnProductSerializerPOST, method='bulk_post', many=True
)
single_post_request_decorator = custom_swagger_generator(
    serializer_class=ReturnProductSerializerPOST, method='single_post', many=False
)
bulk_patch_request_decorator = custom_swagger_generator(
    serializer_class=ReturnProductSerializer, method='bulk_patch', many=True
)
single_patch_request_decorator = custom_swagger_generator(
    serializer_class=ReturnProductSerializer, method='single_patch', many=False
)
bulk_get_decorator = custom_swagger_generator(
    serializer_class=ReturnProductSerializer, method='bulk_get', many=True
)
single_get_decorator = custom_swagger_generator(
    serializer_class=ReturnProductSerializer, method='single_get', many=False
)
bulk_delete_request_decorator = custom_swagger_generator(
    serializer_class=ReturnProductSerializer, method='bulk_delete', many=True
)
single_delete_request_decorator = custom_swagger_generator(
    serializer_class=ReturnProductSerializer, method='single_delete', many=False
)


# Workflow & Field Actions
action_verify_decorator = action_swagger_documentation(
    summaries="Verify/Unverify return product",
    action_name="verify",
    description="Verify or unverify the return with quality assessment (useful/repack)",
    serializer_class=VerifyActionSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_change_return_type_decorator = action_swagger_documentation(
    summaries="Change return type",
    action_name="change_return_type",
    description="Update return classification before verification",
    serializer_class=ChangeReturnTypeSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_change_receiver_unit_decorator = action_swagger_documentation(
    summaries="Change receiver unit",
    action_name="change_receiver_unit",
    description="Update receiving unit before verification",
    serializer_class=ChangeReceiverUnitSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_change_useful_status_decorator = action_swagger_documentation(
    summaries="Change useful status",
    action_name="change_useful_status",
    description="Mark as useful or not before verification",
    serializer_class=ChangeUsefulStatusSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_change_repack_status_decorator = action_swagger_documentation(
    summaries="Change repack status",
    action_name="change_repack_status",
    description="Indicate repackaging need before verification",
    serializer_class=ChangeRepackStatusSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)