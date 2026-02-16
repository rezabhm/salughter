# apps/log/views.py
"""
API views for managing request logs (MongoEngine Documents).

This view provides CRUD operations on request logs with:
- Role-based access control (currently admin-only)
- Custom Swagger documentation via decorator
- Support for single + bulk operations (POST/PATCH/DELETE/GET)

Note: Logs are typically append-only. Bulk delete / patch should be used carefully.
"""

from django.utils.decorators import method_decorator
from rest_framework import status
from rest_framework.response import Response

from apps.log.documents import RequestLog  # ← updated name from previous refactor
from apps.log.serializers import (
    RequestLogSerializer,
    RequestLogCreateSerializer,
)

from utils.CustomAPIView.api_view import CustomAPIView
from utils.swagger_utils.custom_swagger_generator import custom_swagger_generator


@method_decorator(
    name="bulk_post_request",
    decorator=custom_swagger_generator(
        serializer_class=RequestLogCreateSerializer,
        method="bulk_post",
        many=True,
    ),
)
@method_decorator(
    name="single_post_request",
    decorator=custom_swagger_generator(
        serializer_class=RequestLogCreateSerializer,
        method="single_post",
        many=False,
    ),
)
@method_decorator(
    name="bulk_patch_request",
    decorator=custom_swagger_generator(
        serializer_class=RequestLogSerializer,
        method="bulk_patch",
        many=True,
    ),
)
@method_decorator(
    name="single_patch_request",
    decorator=custom_swagger_generator(
        serializer_class=RequestLogSerializer,
        method="single_patch",
        many=False,
    ),
)
@method_decorator(
    name="bulk_get",
    decorator=custom_swagger_generator(
        serializer_class=RequestLogSerializer,
        method="bulk_get",
        many=True,
    ),
)
@method_decorator(
    name="single_get",
    decorator=custom_swagger_generator(
        serializer_class=RequestLogSerializer,
        method="single_get",
        many=False,
    ),
)
@method_decorator(
    name="bulk_delete_request",
    decorator=custom_swagger_generator(
        serializer_class=RequestLogSerializer,
        method="bulk_delete",
        many=True,
    ),
)
@method_decorator(
    name="single_delete_request",
    decorator=custom_swagger_generator(
        serializer_class=RequestLogSerializer,
        method="single_delete",
        many=False,
    ),
)
class RequestLogAPIView(CustomAPIView):
    """
    API endpoint for request logs.

    Supports:
    - GET     → list / retrieve logs
    - POST    → create single or bulk logs (usually internal/middleware only)
    - PATCH   → partial update single or bulk
    - DELETE  → delete single or bulk

    All operations restricted to admin role by default.
    """

    # ── Configuration ───────────────────────────────────────────────────────────
    model = RequestLog
    lookup_field = "id"

    # Default ordering (newest first) – adjust based on your needs
    ordering = ["-id"]  # assuming id is ObjectId / timestamp-based

    # Serializers per HTTP method
    serializer_classes = {
        "GET": RequestLogSerializer,
        "POST": RequestLogCreateSerializer,
        "PATCH": RequestLogSerializer,
    }

    # Role-based access – very restrictive for logs
    allowed_roles = {
        "GET": ["admin"],
        "POST": ["admin"],     # ← usually should be internal only, not exposed
        "PATCH": ["admin"],
        "DELETE": ["admin"],
    }

    def get_queryset(self):
        """
        Return all request logs, ordered by newest first.

        Override this method if you want to add filtering, pagination limits,
        or user-based restrictions in the future.
        """
        return RequestLog.objects.order_by(*self.ordering)

    def create(self, request, *args, **kwargs):
        """
        Handle single or bulk creation of logs.
        Usually called internally (middleware), not public API.
        """
        many = isinstance(request.data, list)
        serializer = self.get_serializer(data=request.data, many=many)

        serializer.is_valid(raise_exception=True)
        serializer.save()  # assuming create() on serializer handles .save()

        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, *args, **kwargs):
        """Handle single or bulk partial updates."""
        pass
