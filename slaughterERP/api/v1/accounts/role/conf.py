# api/v1/accounts/role/conf.py
"""
Standardized HTTP response helpers for consistent API responses.
These functions ensure uniform structure across all endpoints.
"""

from rest_framework.response import Response
from rest_framework import status


def http_ok(data=None, message: str = "Success"):
    """Return 200 OK response with standardized format."""
    payload = {"success": True, "message": message, "data": data or {}}
    return Response(payload, status=status.HTTP_200_OK)


def http_created(data=None, message: str = "Resource created successfully"):
    """Return 201 Created response."""
    payload = {"success": True, "message": message, "data": data or {}}
    return Response(payload, status=status.HTTP_201_CREATED)


def http_bad_request(errors: dict, message: str = "Bad Request"):
    """Return 400 Bad Request with validation errors."""
    payload = {"success": False, "message": message, "errors": errors}
    return Response(payload, status=status.HTTP_400_BAD_REQUEST)


def http_unauthorized(message: str = "Authentication required"):
    """Return 401 Unauthorized."""
    payload = {"success": False, "message": message, "errors": {}}
    return Response(payload, status=status.HTTP_401_UNAUTHORIZED)


def http_forbidden(message: str = "Permission denied"):
    """Return 403 Forbidden."""
    payload = {"success": False, "message": message, "errors": {}}
    return Response(payload, status=status.HTTP_403_FORBIDDEN)


def http_not_found(message: str = "Resource not found"):
    """Return 404 Not Found."""
    payload = {"success": False, "message": message, "errors": {}}
    return Response(payload, status=status.HTTP_404_NOT_FOUND)


def http_no_content(message: str = "Resource deleted successfully"):
    """Return 204 No Content."""
    payload = {"success": True, "message": message, "data": {}}
    return Response(payload, status=status.HTTP_204_NO_CONTENT)