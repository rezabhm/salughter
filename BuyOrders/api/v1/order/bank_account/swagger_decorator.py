# api/v1/core/bank_account/swagger_decorator.py

"""
Swagger/OpenAPI decorators for BankAccount API endpoints.

Defines decorators for all standard CRUD operations to provide complete
and accurate API documentation through the custom_swagger_generator utility.
"""
from apps.orders.serializers import BankAccountSerializer
from utils.swagger_utils.custom_swagger_generator import custom_swagger_generator

from .swagger import BankAccountDetailSwagger, BankAccountCreateSwagger
from .conf import http_200, http_201, http_404, http_400


# Standard CRUD operation decorators

bulk_post_request_decorator = custom_swagger_generator(
    serializer_class=BankAccountCreateSwagger,
    method='bulk_post',
    many=True,
)

single_post_request_decorator = custom_swagger_generator(
    serializer_class=BankAccountCreateSwagger,
    method='single_post',
    many=False,
)

bulk_patch_request_decorator = custom_swagger_generator(
    serializer_class=BankAccountDetailSwagger,
    method='bulk_patch',
    many=True,
)

single_patch_request_decorator = custom_swagger_generator(
    serializer_class=BankAccountDetailSwagger,
    method='single_patch',
    many=False,
)

bulk_get_decorator = custom_swagger_generator(
    serializer_class=BankAccountDetailSwagger,
    method='bulk_get',
    many=True,
)

single_get_decorator = custom_swagger_generator(
    serializer_class=BankAccountDetailSwagger,
    method='single_get',
    many=False,
)

bulk_delete_request_decorator = custom_swagger_generator(
    serializer_class=BankAccountDetailSwagger,
    method='bulk_delete',
    many=True,
)

single_delete_request_decorator = custom_swagger_generator(
    serializer_class=BankAccountDetailSwagger,
    method='single_delete',
    many=False,
)