# api/v1/core/bank_account/views.py

"""
API endpoint for managing BankAccount documents.

Provides complete CRUD operations for bank accounts used throughout the system
(for company and seller payments). Enforces uniqueness on account_number and
includes full Swagger documentation and role-based access control.
"""

from django.utils.decorators import method_decorator

from .swagger_decorator import (
    bulk_post_request_decorator,
    single_post_request_decorator,
    bulk_patch_request_decorator,
    single_patch_request_decorator,
    bulk_get_decorator,
    single_get_decorator,
    bulk_delete_request_decorator,
    single_delete_request_decorator,
)

from apps.orders.documents import BankAccount
from apps.orders.serializers import BankAccountSerializer, BankAccountSerializerPOST
from utils.CustomAPIView.api_view import CustomAPIView


@method_decorator(name='bulk_post_request', decorator=bulk_post_request_decorator)
@method_decorator(name='single_post_request', decorator=single_post_request_decorator)
@method_decorator(name='bulk_patch_request', decorator=bulk_patch_request_decorator)
@method_decorator(name='single_patch_request', decorator=single_patch_request_decorator)
@method_decorator(name='bulk_get', decorator=bulk_get_decorator)
@method_decorator(name='single_get', decorator=single_get_decorator)
@method_decorator(name='bulk_delete_request', decorator=bulk_delete_request_decorator)
@method_decorator(name='single_delete_request', decorator=single_delete_request_decorator)
class BankAccountAPIView(CustomAPIView):
    """
    Full-featured CRUD API view for BankAccount management.

    Features:
      - Unique account_number enforcement
      - Role-based permissions
      - Elasticsearch-powered search
      - Comprehensive Swagger documentation
    """

    model = BankAccount
    lookup_field = 'id'
    ordering_fields = 'owner_name'  # Alphabetical by owner name

    serializer_class = {
        'GET': BankAccountSerializer,
        'POST': BankAccountSerializerPOST,
        'PATCH': BankAccountSerializer,
        'PERFORM_ACTION': {}
    }

    allowed_roles = {
        'GET': ['admin', 'finance'],
        'POST': ['admin', 'finance'],
        'PATCH': ['admin', 'finance'],
        'DELETE': ['admin'],
    }

    elasticsearch_index_name = 'bank_account'
    elasticsearch_fields = ["owner_name", "account_number"]

    def get_queryset(self):
        """
        Base queryset for list and retrieve operations.

        Returns all BankAccount documents. Can be extended with custom filtering
        (e.g., by owner_name or active status) if required.
        """
        return BankAccount.objects()