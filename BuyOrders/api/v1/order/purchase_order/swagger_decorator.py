# api/v1/orders/purchase_order/swagger_decorator.py

"""
Swagger/OpenAPI decorators for PurchaseOrder API endpoints.

Provides complete documentation for standard CRUD operations
and all custom workflow actions in the purchase lifecycle.
"""

from utils.swagger_utils.custom_swagger_generator import custom_swagger_generator, action_swagger_documentation

from apps.orders.serializers import PurchaseOrderSerializer, PurchaseOrderSerializerPOST
from .swagger import (
    ApprovedByFinanceSwagger,
    ApprovedByPurchaserSwagger,
    PurchasedSwagger,
    ReceivedSwagger,
    DoneSwagger,
    CancelledSwagger,
)
from .conf import http_200, http_201, http_404, http_400


# Standard CRUD decorators
bulk_post_request_decorator = custom_swagger_generator(
    serializer_class=PurchaseOrderSerializerPOST,
    method='bulk_post',
    many=True,
)

single_post_request_decorator = custom_swagger_generator(
    serializer_class=PurchaseOrderSerializerPOST,
    method='single_post',
    many=False,
)

bulk_patch_request_decorator = custom_swagger_generator(
    serializer_class=PurchaseOrderSerializer,
    method='bulk_patch',
    many=True,
)

single_patch_request_decorator = custom_swagger_generator(
    serializer_class=PurchaseOrderSerializer,
    method='single_patch',
    many=False,
)

bulk_get_decorator = custom_swagger_generator(
    serializer_class=PurchaseOrderSerializer,
    method='bulk_get',
    many=True,
)

single_get_decorator = custom_swagger_generator(
    serializer_class=PurchaseOrderSerializer,
    method='single_get',
    many=False,
)

bulk_delete_request_decorator = custom_swagger_generator(
    serializer_class=PurchaseOrderSerializer,
    method='bulk_delete',
    many=True,
)

single_delete_request_decorator = custom_swagger_generator(
    serializer_class=PurchaseOrderSerializer,
    method='single_delete',
    many=False,
)


# Custom workflow action decorators
action_approved_by_finance_decorator = action_swagger_documentation(
    summaries='Approve/Reject by Finance',
    action_name='approved_by_finance',
    description='Finance department approves or rejects the purchase request, transitioning status accordingly.',
    serializer_class=ApprovedByFinanceSwagger,
    res={'200': http_200, '400': http_400, '404': http_404}
)

action_approved_by_purchaser_decorator = action_swagger_documentation(
    summaries='Approve/Reject by Purchaser',
    action_name='approved_by_purchaser',
    description='Purchaser approves or rejects, providing estimated price and planned purchase date on approval.',
    serializer_class=ApprovedByPurchaserSwagger,
    res={'200': http_200, '400': http_400, '404': http_404}
)

action_purchased_decorator = action_swagger_documentation(
    summaries='Mark as Purchased',
    action_name='purchased',
    description='Record purchase execution success/failure and final negotiated price.',
    serializer_class=PurchasedSwagger,
    res={'200': http_200, '400': http_400, '404': http_404}
)

action_received_decorator = action_swagger_documentation(
    summaries='Mark as Received',
    action_name='received',
    description='Record goods receipt success/failure and whether a factor/invoice was received.',
    serializer_class=ReceivedSwagger,
    res={'200': http_200, '400': http_400, '404': http_404}
)

action_done_decorator = action_swagger_documentation(
    summaries='Mark as Done',
    action_name='done',
    description='Finalize the purchase order after all steps are completed.',
    serializer_class=DoneSwagger,
    res={'200': http_200, '400': http_400, '404': http_404}
)

action_cancelled_decorator = action_swagger_documentation(
    summaries='Cancel Purchase Order',
    action_name='cancelled',
    description='Cancel the purchase order at any stage before completion.',
    serializer_class=CancelledSwagger,
    res={'200': http_200, '400': http_400, '404': http_404}
)