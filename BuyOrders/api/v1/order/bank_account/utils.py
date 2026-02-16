# api/v1/core/bank_account/utils.py

"""
Utility functions for BankAccount operations.

Provides helper functions for common tasks such as unique constraint validation
on account_number and custom create/update logic. These utilities ensure data
integrity and can be extended for additional business rules.
"""

from django.http import JsonResponse
from rest_framework import status as http_status

from apps.orders.documents import BankAccount


SUCCESS_RESPONSE = {"message": "Operation completed successfully"}
NOT_FOUND_RESPONSE = {"message": "Bank account not found"}
DUPLICATE_ACCOUNT_RESPONSE = {"error": "A bank account with this account number already exists"}


def validate_unique_account_number(account_number: str, exclude_id: str = None) -> bool:
    """
    Ensure the provided account number is unique across all BankAccount documents.

    Args:
        account_number (str): The account number to validate.
        exclude_id (str, optional): ID of the current object to exclude during updates.

    Returns:
        bool: True if the account number is unique (or belongs to the excluded object),
              False if a duplicate exists.
    """
    query = {"account_number": account_number}
    if exclude_id:
        query["id__ne"] = exclude_id

    return BankAccount.objects(**query).first() is None


def custom_create_handler(validated_data: dict, user: str = "system") -> JsonResponse:
    """
    Custom creation logic for BankAccount with unique account number enforcement.

    Args:
        validated_data (dict): Serializer-validated data for creation.
        user (str): Username performing the action (for potential audit logging).

    Returns:
        JsonResponse: HTTP 201 on success or 400 on validation failure.
    """
    if not validate_unique_account_number(validated_data["account_number"]):
        return JsonResponse(
            DUPLICATE_ACCOUNT_RESPONSE,
            status=http_status.HTTP_400_BAD_REQUEST
        )

    bank_account = BankAccount(**validated_data)
    bank_account.save()

    return JsonResponse(
        {**SUCCESS_RESPONSE, "id": bank_account.id},
        status=http_status.HTTP_201_CREATED
    )


def custom_update_handler(instance: BankAccount, validated_data: dict) -> JsonResponse:
    """
    Custom partial update logic with account number uniqueness check.

    Args:
        instance (BankAccount): The existing BankAccount instance.
        validated_data (dict): Partial data to update.

    Returns:
        JsonResponse: HTTP 200 on success or 400 on validation failure.
    """
    new_account_number = validated_data.get("account_number", instance.account_number)

    if new_account_number != instance.account_number:
        if not validate_unique_account_number(new_account_number, exclude_id=instance.id):
            return JsonResponse(
                DUPLICATE_ACCOUNT_RESPONSE,
                status=http_status.HTTP_400_BAD_REQUEST
            )

    for attr, value in validated_data.items():
        setattr(instance, attr, value)

    instance.save()

    return JsonResponse(
        {**SUCCESS_RESPONSE, "id": instance.id},
        status=http_status.HTTP_200_OK
    )