# api/v1/warehouse/transaction/swagger_decorator.py
"""
Swagger decorators for all Transaction API endpoints.
"""

from .conf import http_200, http_404, http_400
from .swagger import (
    VerifyActionSwagger,
    ChangeQuantitySwagger,
    ChangeStorageLocationSwagger,
    AddDescriptionSwagger,
)
from apps.warehouse.serializer import TransactionSerializer, TransactionSerializerPOST
from utils.swagger_utils.custom_swagger_generator import custom_swagger_generator, action_swagger_documentation


# CRUD Decorators
bulk_post_request_decorator = custom_swagger_generator(
    serializer_class=TransactionSerializerPOST, method='bulk_post', many=True
)
single_post_request_decorator = custom_swagger_generator(
    serializer_class=TransactionSerializerPOST, method='single_post', many=False
)
bulk_patch_request_decorator = custom_swagger_generator(
    serializer_class=TransactionSerializer, method='bulk_patch', many=True
)
single_patch_request_decorator = custom_swagger_generator(
    serializer_class=TransactionSerializer, method='single_patch', many=False
)
bulk_get_decorator = custom_swagger_generator(
    serializer_class=TransactionSerializer, method='bulk_get', many=True
)
single_get_decorator = custom_swagger_generator(
    serializer_class=TransactionSerializer, method='single_get', many=False
)
bulk_delete_request_decorator = custom_swagger_generator(
    serializer_class=TransactionSerializer, method='bulk_delete', many=True
)
single_delete_request_decorator = custom_swagger_generator(
    serializer_class=TransactionSerializer, method='single_delete', many=False
)


# Workflow & Field Actions
action_verify_decorator = action_swagger_documentation(
    summaries="Verify/Unverify transaction",
    action_name="verify",
    description="Verify or unverify transaction. Verification blocked if warehouse is inactive.",
    serializer_class=VerifyActionSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_change_quantity_decorator = action_swagger_documentation(
    summaries="Change transaction quantity",
    action_name="change_quantity",
    description="Update weight/number before verification",
    serializer_class=ChangeQuantitySwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_change_storage_location_decorator = action_swagger_documentation(
    summaries="Change storage location",
    action_name="change_storage_location",
    description="Update storage location before verification",
    serializer_class=ChangeStorageLocationSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_add_description_decorator = action_swagger_documentation(
    summaries="Add/Update description",
    action_name="add_description",
    description="Add or update transaction notes before verification",
    serializer_class=AddDescriptionSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)