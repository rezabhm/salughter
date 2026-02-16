# api/v1/product/product_category/conf.py
"""
Standardized HTTP response helpers for product_category module.
"""

from rest_framework.response import Response
from rest_framework import status


def http_ok(data=None, message: str = "Success"):
    payload = {"success": True, "message": message, "data": data or {}}
    return Response(payload, status=status.HTTP_200_OK)


def http_created(data=None, message: str = "Resource created successfully"):
    payload = {"success": True, "message": message, "data": data or {}}
    return Response(payload, status=status.HTTP_201_CREATED)


def http_bad_request(errors: dict, message: str = "Bad Request"):
    payload = {"success": False, "message": message, "errors": errors}
    return Response(payload, status=status.HTTP_400_BAD_REQUEST)


def http_conflict(message: str = "Conflict"):
    payload = {"success": False, "message": message, "errors": {}}
    return Response(payload, status=status.HTTP_409_CONFLICT)


def http_no_content(message: str = "Resource deleted successfully"):
    payload = {"success": True, "message": message, "data": {}}
    return Response(payload, status=status.HTTP_204_NO_CONTENT)