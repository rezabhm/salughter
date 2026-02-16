# api/v1/core/bank_account/swagger.py

"""
Swagger-specific serializer classes for BankAccount API documentation.

These classes define request and response schemas used exclusively for
OpenAPI/Swagger generation, ensuring clear and accurate API documentation.
"""

from apps.orders.documents import BankAccount
from utils.CustomSerializer.custom_serializer import CustomSerializer


class BankAccountDetailSwagger(CustomSerializer):
    """Schema for retrieving or updating an existing BankAccount."""
    class Meta:
        model = BankAccount
        fields = ['id', 'owner_name', 'account_number']


class BankAccountCreateSwagger(CustomSerializer):
    """Schema for creating a new BankAccount."""
    class Meta:
        model = BankAccount
        fields = ['owner_name', 'account_number']