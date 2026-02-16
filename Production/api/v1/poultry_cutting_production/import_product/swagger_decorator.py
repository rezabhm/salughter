# api/v1/poultry_cutting_production/import_product/swagger_decorator.py
"""
Swagger decorators for all PoultryCuttingImportProduct API endpoints.

Provides professional documentation for CRUD and verification/cancellation workflow.
"""

from api.v1.poultry_cutting_production.import_product.conf import http_200, http_404, http_400
from api.v1.poultry_cutting_production.import_product.swagger import WorkflowActionSwagger
from apps.poultry_cutting_production.serializers.poultry_cutting_import_product_serializer import (
    PoultryCuttingImportProductSerializer,
    PoultryCuttingImportProductSerializerPOST,
)
from utils.swagger_utils.custom_swagger_generator import custom_swagger_generator, action_swagger_documentation


# CRUD Decorators
bulk_post_request_decorator = custom_swagger_generator(
    serializer_class=PoultryCuttingImportProductSerializerPOST, method='bulk_post', many=True
)
single_post_request_decorator = custom_swagger_generator(
    serializer_class=PoultryCuttingImportProductSerializerPOST, method='single_post', many=False
)
bulk_patch_request_decorator = custom_swagger_generator(
    serializer_class=PoultryCuttingImportProductSerializer, method='bulk_patch', many=True
)
single_patch_request_decorator = custom_swagger_generator(
    serializer_class=PoultryCuttingImportProductSerializer, method='single_patch', many=False
)
bulk_get_decorator = custom_swagger_generator(
    serializer_class=PoultryCuttingImportProductSerializer, method='bulk_get', many=True
)
single_get_decorator = custom_swagger_generator(
    serializer_class=PoultryCuttingImportProductSerializer, method='single_get', many=False
)
bulk_delete_request_decorator = custom_swagger_generator(
    serializer_class=PoultryCuttingImportProductSerializer, method='bulk_delete', many=True
)
single_delete_request_decorator = custom_swagger_generator(
    serializer_class=PoultryCuttingImportProductSerializer, method='single_delete', many=False
)


# Workflow Actions
action_verify_decorator = action_swagger_documentation(
    summaries="Verify import product",
    action_name="verify",
    description="Mark the import product as verified (or unverified)",
    serializer_class=WorkflowActionSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_cancel_decorator = action_swagger_documentation(
    summaries="Cancel import product",
    action_name="cancel",
    description="Cancel the import product (irreversible)",
    serializer_class=WorkflowActionSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)