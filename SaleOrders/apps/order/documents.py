# app/orders/documents.py
import mongoengine as mongo

from utils.id_generator import id_generator
from apps.core.documents import Product, DateUser, CheckStatus, Car


class Order(mongo.Document):
    """
    Represents a customer order in the system.
    Includes customer details, associated car, and workflow statuses
    for attachment, verification, and cancellation.
    """
    id = mongo.StringField(
        primary_key=True,
        default=lambda: id_generator("Order")
    )
    customer = mongo.StringField(required=True)

    # Creation audit trail
    create = mongo.EmbeddedDocumentField(DateUser)

    car = mongo.ReferenceField(Car)

    # Workflow status fields
    attachment_status = mongo.EmbeddedDocumentField(CheckStatus)
    cancelled = mongo.EmbeddedDocumentField(CheckStatus)
    verified = mongo.EmbeddedDocumentField(CheckStatus)

    meta = {
        "collection": "order",
        "indexes": ["customer", "car", {"fields": ["create.date"], "name": "create_date_idx"}],
    }

    def __str__(self) -> str:
        return f"Order {self.id} | Customer: {self.customer}"


class OrderItem(mongo.Document):
    """
    Individual item within an Order.
    Specifies product, quantity (number), and weight.
    """
    id = mongo.StringField(
        primary_key=True,
        default=lambda: id_generator("OrderItem")
    )

    product = mongo.StringField(required=True)
    weight = mongo.FloatField(default=0.0, min_value=0)
    number = mongo.IntField(default=0, min_value=0)

    order = mongo.ReferenceField(
        Order,
        required=True,
        reverse_delete_rule=mongo.CASCADE
    )

    # Creation audit trail
    create = mongo.EmbeddedDocumentField(DateUser)

    meta = {
        "collection": "order_item",
        "indexes": ["order", "product"],
    }

    def __str__(self) -> str:
        return f"OrderItem {self.id} | {self.product} | Qty: {self.number} | Weight: {self.weight}"