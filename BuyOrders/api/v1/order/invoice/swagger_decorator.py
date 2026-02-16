# api/v1/orders/invoice/swagger_decorator.py

"""
Swagger/OpenAPI decorators for Invoice API endpoints.

Provides complete documentation for standard CRUD operations
and all custom workflow actions.
"""

from utils.swagger_utils.custom_swagger_generator import custom_swagger_generator, action_swagger_documentation

from apps.orders.serializers import InvoiceSerializer, InvoiceSerializerPOST
from .swagger import AddPurchaseOrdersSwagger, MarkPaymentStatusSwagger, CancelInvoiceSwagger
from .conf import http_200, http_201, http_404, http_400


# Standard CRUD decorators
bulk_post_request_decorator = custom_swagger_generator(
    serializer_class=InvoiceSerializerPOST,
    method='bulk_post',
    many=True,
)

single_post_request_decorator = custom_swagger_generator(
    serializer_class=InvoiceSerializerPOST,
    method='single_post',
    many=False,
)

bulk_patch_request_decorator = custom_swagger_generator(
    serializer_class=InvoiceSerializer,
    method='bulk_patch',
    many=True,
)

single_patch_request_decorator = custom_swagger_generator(
    serializer_class=InvoiceSerializer,
    method='single_patch',
    many=False,
)

bulk_get_decorator = custom_swagger_generator(
    serializer_class=InvoiceSerializer,
    method='bulk_get',
    many=True,
)

single_get_decorator = custom_swagger_generator(
    serializer_class=InvoiceSerializer,
    method='single_get',
    many=False,
)

bulk_delete_request_decorator = custom_swagger_generator(
    serializer_class=InvoiceSerializer,
    method='bulk_delete',
    many=True,
)

single_delete_request_decorator = custom_swagger_generator(
    serializer_class=InvoiceSerializer,
    method='single_delete',
    many=False,
)


# Custom action decorators
action_add_purchase_orders_decorator = action_swagger_documentation(
    summaries='Add Purchase Orders to Invoice',
    action_name='add_purchase_orders',
    description='Link multiple PurchaseOrder documents to this invoice and automatically set have_factor=True on each linked PurchaseOrder.',
    serializer_class=AddPurchaseOrdersSwagger,
    res={'200': {'message': 'Purchase orders successfully added to invoice'}, '404': http_404, '400': http_400}
)

action_mark_as_paid_decorator = action_swagger_documentation(
    summaries='Mark Invoice as Paid',
    action_name='mark_as_paid',
    description='Set the invoice payment status to paid. Only allowed for issued or partially paid invoices.',
    serializer_class=MarkPaymentStatusSwagger,
    res={'200': {'message': 'Invoice marked as paid'}, '400': http_400}
)

action_mark_as_unpaid_decorator = action_swagger_documentation(
    summaries='Mark Invoice as Unpaid',
    action_name='mark_as_unpaid',
    description='Revert the invoice payment status to unpaid. Only allowed for paid or partially paid invoices.',
    serializer_class=MarkPaymentStatusSwagger,
    res={'200': {'message': 'Invoice marked as unpaid'}, '400': http_400}
)

action_cancel_invoice_decorator = action_swagger_documentation(
    summaries='Cancel Invoice',
    action_name='cancel_invoice',
    description='Cancel the invoice and optionally detach linked purchase orders. Only allowed in draft or issued state.',
    serializer_class=CancelInvoiceSwagger,
    res={'200': {'message': 'Invoice cancelled successfully'}, '400': http_400}
)