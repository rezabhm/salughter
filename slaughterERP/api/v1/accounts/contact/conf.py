# api/v1/accounts/contact/conf.py
"""
Standardized HTTP response helpers for the Contact API module.

Provides consistent response formatting across all endpoints.
"""

from rest_framework import status
from rest_framework.response import Response


def http_ok(data=None, message: str = "Operation completed successfully") -> Response:
    payload = {"message": message}
    if data is not None:
        payload["data"] = data
    return Response(payload, status=status.HTTP_200_OK)


def http_created(data=None, message: str = "Resource created successfully") -> Response:
    payload = {"message": message}
    if data is not None:
        payload["data"] = data
    return Response(payload, status=status.HTTP_201_CREATED)


def http_bad_request(message: str = "Invalid request data") -> Response:
    return Response({"message": message, "data": None}, status=status.HTTP_400_BAD_REQUEST)


def http_not_found(message: str = "Resource not found") -> Response:
    return Response({"message": message, "data": None}, status=status.HTTP_404_NOT_FOUND)


def http_forbidden(message: str = "You do not have permission to perform this action") -> Response:
    return Response({"message": message, "data": None}, status=status.HTTP_403_FORBIDDEN)