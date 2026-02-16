# api/v1/orders/payment/swagger_decorator.py

"""
Swagger/OpenAPI decorators for Payment API endpoints.

Defines documentation for standard CRUD operations and all custom
workflow actions related to payment lifecycle management.
"""

from utils.swagger_utils.custom_swagger_generator import custom_swagger_generator, action_swagger_documentation

from apps.orders.serializers import PaymentSerializer, PaymentSerializerPOST
from .swagger import AttachInvoiceSwagger, EmptyActionSwagger
from .conf import http_200, http_201, http_404, http_400


# Standard CRUD decorators
bulk_post_request_decorator = custom_swagger_generator(
    serializer_class=PaymentSerializerPOST,
    method='bulk_post',
    many=True,
)

single_post_request_decorator = custom_swagger_generator(
    serializer_class=PaymentSerializerPOST,
    method='single_post',
    many=False,
)

bulk_patch_request_decorator = custom_swagger_generator(
    serializer_class=PaymentSerializer,
    method='bulk_patch',
    many=True,
)

single_patch_request_decorator = custom_swagger_generator(
    serializer_class=PaymentSerializer,
    method='single_patch',
    many=False,
)

bulk_get_decorator = custom_swagger_generator(
    serializer_class=PaymentSerializer,
    method='bulk_get',
    many=True,
)

single_get_decorator = custom_swagger_generator(
    serializer_class=PaymentSerializer,
    method='single_get',
    many=False,
)

bulk_delete_request_decorator = custom_swagger_generator(
    serializer_class=PaymentSerializer,
    method='bulk_delete',
    many=True,
)

single_delete_request_decorator = custom_swagger_generator(
    serializer_class=PaymentSerializer,
    method='single_delete',
    many=False,
)


# Custom workflow action decorators
action_confirm_payment_decorator = action_swagger_documentation(
    summaries='Confirm Payment',
    action_name='confirm_payment',
    description='Manually confirm a pending payment (e.g., after bank verification).',
    serializer_class=EmptyActionSwagger,
    res={'200': {'message': 'Payment confirmed successfully'}, '400': http_400}
)

action_cancel_payment_decorator = action_swagger_documentation(
    summaries='Cancel Payment',
    action_name='cancel_payment',
    description='Cancel a pending or confirmed payment before settlement.',
    serializer_class=EmptyActionSwagger,
    res={'200': {'message': 'Payment cancelled successfully'}, '400': http_400}
)

action_refund_payment_decorator = action_swagger_documentation(
    summaries='Refund Payment',
    action_name='refund_payment',
    description='Initiate a refund for a confirmed payment.',
    serializer_class=EmptyActionSwagger,
    res={'200': {'message': 'Payment refunded successfully'}, '400': http_400}
)

action_attach_to_invoice_decorator = action_swagger_documentation(
    summaries='Attach Payment to Invoice',
    action_name='attach_to_invoice',
    description='Link this payment record to a specific invoice. Prevents double-linking and checks invoice status.',
    serializer_class=AttachInvoiceSwagger,
    res={'200': {'message': 'Payment successfully linked to invoice'}, '400': http_400, '404': http_404}
)