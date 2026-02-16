# api/v1/orders/order/swagger_decorator.py
"""
Swagger decorators for all Order API endpoints.

Provides comprehensive, professional API documentation with clear summaries,
descriptions, and response schemas for both standard CRUD and custom actions.
"""

from .conf import http_200, http_404, http_400
from .swagger import (
    AttachmentStatusActionSwagger,
    VerifiedActionSwagger,
    CancelledActionSwagger,
    ChangeCustomerSwagger,
    ChangeCarSwagger,
)
from apps.order.serializer import OrderSerializer, OrderSerializerPOST
from utils.swagger_utils.custom_swagger_generator import custom_swagger_generator, action_swagger_documentation


# CRUD Decorators
bulk_post_request_decorator = custom_swagger_generator(
    serializer_class=OrderSerializerPOST, method='bulk_post', many=True
)
single_post_request_decorator = custom_swagger_generator(
    serializer_class=OrderSerializerPOST, method='single_post', many=False
)
bulk_patch_request_decorator = custom_swagger_generator(
    serializer_class=OrderSerializer, method='bulk_patch', many=True
)
single_patch_request_decorator = custom_swagger_generator(
    serializer_class=OrderSerializer, method='single_patch', many=False
)
bulk_get_decorator = custom_swagger_generator(
    serializer_class=OrderSerializer, method='bulk_get', many=True
)
single_get_decorator = custom_swagger_generator(
    serializer_class=OrderSerializer, method='single_get', many=False
)
bulk_delete_request_decorator = custom_swagger_generator(
    serializer_class=OrderSerializer, method='bulk_delete', many=True
)
single_delete_request_decorator = custom_swagger_generator(
    serializer_class=OrderSerializer, method='single_delete', many=False
)


# Custom Action Decorators
action_attachment_status_decorator = action_swagger_documentation(
    summaries="Set attachment status",
    action_name="attachment_status",
    description="Confirm or revoke attachment submission for the order",
    serializer_class=AttachmentStatusActionSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_verified_decorator = action_swagger_documentation(
    summaries="Set verification status",
    action_name="verified",
    description="Mark order as verified or revert to pending verification",
    serializer_class=VerifiedActionSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_cancelled_decorator = action_swagger_documentation(
    summaries="Cancel order",
    action_name="cancelled",
    description="Cancel the order at any stage before completion",
    serializer_class=CancelledActionSwagger,
    res={"200": http_200, "404": http_404},
)

action_change_customer_decorator = action_swagger_documentation(
    summaries="Change customer",
    action_name="change_customer",
    description="Update customer name (only allowed before attachment)",
    serializer_class=ChangeCustomerSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)

action_change_car_decorator = action_swagger_documentation(
    summaries="Change assigned car",
    action_name="change_car",
    description="Update vehicle assignment (allowed before or after attachment)",
    serializer_class=ChangeCarSwagger,
    res={"200": http_200, "404": http_404, "400": http_400},
)