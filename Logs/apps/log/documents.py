"""
MongoEngine document models for application logging / request auditing.

This module defines the structure for storing HTTP request/response logs.
"""

import mongoengine as me

from utils.id_generator import id_generator  # Assuming this generates unique string IDs


class HTTPMethod(me.StringField):
    """Predefined choices for HTTP methods (as a custom field type)."""

    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    PATCH = "PATCH"
    DELETE = "DELETE"
    HEAD = "HEAD"
    OPTIONS = "OPTIONS"

    CHOICES = (
        (GET, "GET"),
        (POST, "POST"),
        (PUT, "PUT"),
        (PATCH, "PATCH"),
        (DELETE, "DELETE"),
        (HEAD, "HEAD"),
        (OPTIONS, "OPTIONS"),
    )

    def __init__(self, **kwargs):
        super().__init__(
            max_length=10,
            choices=self.CHOICES,
            default=self.GET,
            **kwargs
        )


class RequestLog(me.Document):
    """
    Stores details of each incoming HTTP request and its response.

    Used for debugging, auditing, performance analysis and security monitoring.
    """

    # Primary key – custom string ID (assuming id_generator produces unique values)
    id = me.StringField(
        primary_key=True,
        default=lambda: id_generator("RequestLog"),
        description="Unique log identifier (custom format)",
    )

    # ── Core request information ───────────────────────────────────────────────
    method = HTTPMethod(
        required=True,
        description="HTTP method of the request",
    )

    url = me.StringField(
        required=True,
        description="Full requested URL (including query string if present)",
    )

    # ── Request payload & metadata ─────────────────────────────────────────────
    request_body = me.StringField(
        default="",
        description="Raw request body (JSON/string/form-data serialized)",
    )

    request_headers = me.StringField(
        default="",
        description="Serialized request headers (often JSON or stringified dict)",
    )

    request_session = me.StringField(
        default="",
        description="Session data or token-related info at request time",
    )

    # ── Authentication / context ───────────────────────────────────────────────
    token_payload = me.StringField(
        default="",
        description="Decoded JWT / token payload if authentication was used",
    )

    # ── Response information ───────────────────────────────────────────────────
    status_code = me.IntField(
        min_value=100,
        max_value=599,
        default=None,
        description="HTTP status code returned to the client",
    )

    response = me.StringField(
        default="",
        description="Response body (often truncated or JSON serialized)",
    )

    meta = {
        "collection": "request_logs",           # explicit collection name
        "indexes": [
            # Common query patterns
            {"fields": ["-id"]},                # newest first (reverse chronological)
            {"fields": ["method", "status_code"]},
            {"fields": ["url"]},                # prefix search possible
            # Optional: add compound indexes based on your actual queries
            # e.g. {"fields": ["method", "status_code", "-id"]}
        ],
        "ordering": ["-id"],                    # default sort = newest first
        # Consider TTL index if you want auto-expire old logs
        # "expireAfterSeconds": 2592000,        # 30 days (example)
        # "index_background": True,
    }

    def __str__(self):
        return f"{self.method} {self.url} → {self.status_code or '?'}"

    @classmethod
    def from_request_response(cls, request, response, token_payload=None):
        """
        Factory method example – helps creating log entries consistently.

        Usage:
            log = RequestLog.from_request_response(request, response, jwt_data)
            log.save()
        """
        # You would typically call this from middleware/view
        # This is just a skeleton – adapt to your framework
        return cls(
            method=request.method,
            url=request.build_absolute_uri(),
            request_body=request.body.decode(errors="replace") if request.body else "",
            request_headers=str(dict(request.headers)),  # or json.dumps(...)
            request_session=str(request.session) if hasattr(request, "session") else "",
            token_payload=token_payload or "",
            status_code=response.status_code if response else None,
            response=response.content.decode(errors="replace") if response and response.content else "",
        )