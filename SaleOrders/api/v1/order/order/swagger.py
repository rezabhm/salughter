# api/v1/orders/order/swagger.py
"""
Swagger-specific serializers for documenting custom Order actions.

Each action has a dedicated lightweight serializer to clearly define
expected request payload in API documentation.
"""

from utils.CustomSerializer.custom_serializer import CustomSerializer
from apps.order.documents import Order
from apps.core.documents import CheckStatus


class AttachmentStatusActionSwagger(CustomSerializer):
    class Meta:
        model = CheckStatus
        fields = ["status", "description"]


class VerifiedActionSwagger(CustomSerializer):
    class Meta:
        model = CheckStatus
        fields = ["status", "description"]


class CancelledActionSwagger(CustomSerializer):
    class Meta:
        model = CheckStatus
        fields = ["status", "description"]


class ChangeCustomerSwagger(CustomSerializer):
    class Meta:
        model = Order
        fields = ["customer"]


class ChangeCarSwagger(CustomSerializer):
    class Meta:
        model = Order
        fields = ["car"]