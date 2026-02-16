# app/buy/documents.py
import mongoengine as mongo

from apps.core.documents import Car, DateUser, CheckStatus, OrderProductInformation, Price
from utils.id_generator import id_generator


PRODUCTION_STATUS_CHOICES = (
    "pending for verified",
    "pending for received",
    "pending for finished",
    "cancelled",
    "unverified",
    "unreceived",
    "unfinished",
    "done",
)


class ProductionOrder(mongo.Document):
    """
    Main document for managing production/buying orders.
    Tracks the full lifecycle: creation → verification → receiving → finishing → done/cancelled.
    """
    id = mongo.StringField(primary_key=True, default=lambda: id_generator("buy"))

    # References
    car = mongo.ReferenceField(Car, required=True, reverse_delete_rule=mongo.CASCADE)
    order_information = mongo.ReferenceField(
        OrderProductInformation, required=True, reverse_delete_rule=mongo.CASCADE
    )

    # Order requirements
    required_weight = mongo.FloatField(default=0.0, min_value=0)
    required_number = mongo.IntField(default=0, min_value=0)

    # Actual delivery data
    weight = mongo.IntField(min_value=0)      # Actual received weight
    quality = mongo.StringField()             # Quality assessment

    # Current status in workflow
    status = mongo.StringField(choices=PRODUCTION_STATUS_CHOICES, default="pending for verified")

    # Creation audit
    create = mongo.EmbeddedDocumentField(DateUser, required=True, default=DateUser)

    # Workflow checkpoints
    verified = mongo.EmbeddedDocumentField(CheckStatus)
    received = mongo.EmbeddedDocumentField(CheckStatus)
    finished = mongo.EmbeddedDocumentField(CheckStatus)
    done = mongo.EmbeddedDocumentField(CheckStatus)
    cancelled = mongo.EmbeddedDocumentField(CheckStatus)

    # Pricing information
    price = mongo.EmbeddedDocumentField(Price)

    meta = {
        "collection": "production_order",
        "indexes": [
            "car",
            "order_information",
            "status",
            {"fields": ["create.date"], "name": "create_date_idx"},
        ],
    }

    def __str__(self) -> str:
        return f"ProductionOrder {self.id} | {self.order_information.product} | Status: {self.status}"