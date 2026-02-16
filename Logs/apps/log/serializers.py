# apps/log/serializers.py
"""
Serializers for RequestLog documents (MongoEngine).

These serializers handle serialization/deserialization of request logs,
primarily for API responses (read) and possibly creation/logging endpoints.
"""

from rest_framework import serializers

from apps.log.documents import RequestLog  # ← updated model name from previous refactor
# If you still use the old name 'Logs', replace above with:
# from apps.log.documents import Logs as RequestLog


class RequestLogSerializer(serializers.Serializer):
    """
    Full serializer for RequestLog – used mostly for read/list/retrieve operations.

    All fields are included by default.
    Uses Serializer (not ModelSerializer) because we're dealing with MongoEngine Documents,
    not Django ORM models.
    """

    id = serializers.CharField(read_only=True)

    method = serializers.CharField(read_only=True)
    url = serializers.CharField(read_only=True)

    request_body = serializers.CharField(read_only=True, allow_blank=True)
    request_headers = serializers.CharField(read_only=True, allow_blank=True)
    request_session = serializers.CharField(read_only=True, allow_blank=True)

    token_payload = serializers.CharField(read_only=True, allow_blank=True)

    status_code = serializers.IntegerField(read_only=True, allow_null=True)
    response = serializers.CharField(read_only=True, allow_blank=True)

    # Optional: if you ever need write support (rare for logs), you can add
    # create() / update() methods later.

    class Meta:
        # Not required, but good for documentation / third-party tools
        model_reference = RequestLog
        fields = "__all__"


class RequestLogCreateSerializer(serializers.Serializer):
    """
    Serializer used specifically for **creating** new log entries (e.g. from middleware).

    Excludes read-only / auto-generated fields like 'id'.
    Most logging systems should **not** accept these from external requests → internal use only.
    """

    method = serializers.CharField(required=True, max_length=10)
    url = serializers.CharField(required=True)

    request_body = serializers.CharField(required=False, allow_blank=True, default="")
    request_headers = serializers.CharField(required=False, allow_blank=True, default="")
    request_session = serializers.CharField(required=False, allow_blank=True, default="")

    token_payload = serializers.CharField(required=False, allow_blank=True, default="")

    status_code = serializers.IntegerField(required=False, allow_null=True)
    response = serializers.CharField(required=False, allow_blank=True, default="")

    def create(self, validated_data):
        """
        Create and return a new RequestLog document instance.
        (Usually called from middleware or logging utility – not from public API views)
        """
        return RequestLog(**validated_data)

    class Meta:
        model_reference = RequestLog
        fields = [
            "method",
            "url",
            "request_body",
            "request_headers",
            "request_session",
            "token_payload",
            "status_code",
            "response",
        ]
