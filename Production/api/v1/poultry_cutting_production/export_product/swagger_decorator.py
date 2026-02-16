# api/v1/poultry_cutting_production/export_product/swagger_decorator.py
"""
Swagger decorators for all PoultryCuttingExportProduct API endpoints.

Provides professional documentation for CRUD and verification workflow.
"""

from api.v1.poultry_cutting_production.export_product.conf import http_200, http_404, http_400
from api.v1.poultry_cutting_production.export_product.swagger import VerifyActionSwagger
from apps.poultry_cutting_production.serializers.poultry_cutting_export_product_serializer import (
    PoultryCuttingExportProductSerializer,
    PoultryCuttingExportProductSerializerPOST,
)
from utils.swagger_utils.custom_swagger_generator import custom_swagger_generator, action_swagger_documentation


# CRUD Decorators
bulk_post_request_decorator = custom_swagger_generator(
    serializer_class=PoultryCuttingExportProductSerializerPOST, method='bulk_post', many=True
)
single_post_request_decorator = custom_swagger_generator(
    serializer_class=PoultryCuttingExportProductSerializerPOST, method='single_post', many=False
)
bulk_patch_request_decorator = custom_swagger_generator(
    serializer_class=PoultryCuttingExportProductSerializer, method='bulk_patch', many=True
)
single_patch_request_decorator = custom_swagger_generator(
    serializer_class=PoultryCuttingExportProductSerializer, method='single_patch', many=False
)
bulk_get_decorator = custom_swagger_generator(
    serializer_class=PoultryCuttingExportProductSerializer, method='bulk_get', many=True
)
single_get_decorator = custom_swagger_generator(
    serializer_class=PoultryCuttingExportProductSerializer, method='single_get', many=False
)
bulk_delete_request_decorator = custom_swagger_generator(
    serializer_class=PoultryCuttingExportProductSerializer, method='bulk_delete', many=True
)
single_delete_request_decorator = custom_swagger_generator(
    serializer_class=PoultryCuttingExportProductSerializer, method='single_delete', many=False
)


# Workflow Action
action_verify_decorator = action_swagger_documentation(
    summaries="Verify export product",
    action_name="verify",
    description="Mark the export product as verified (or unverified) by the receiver unit",
    serializer_class=VerifyActionSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)