# apps/core/documents.py
import mongoengine as mongo
from django.utils import timezone

from utils.id_generator import id_generator


class DateUser(mongo.EmbeddedDocument):
    """
    Embedded document to track creation/modification date and user.
    Used across the application for audit purposes.
    """
    date = mongo.StringField(default=lambda: str(timezone.now()))
    # Alternative (recommended for proper datetime handling):
    # date = mongo.DateTimeField(default=timezone.now)
    user = mongo.StringField()

    def __str__(self) -> str:
        return f"{self.date} by {self.user or 'Unknown'}"


class CheckStatus(mongo.EmbeddedDocument):
    """
    Embedded document to track approval/check status with user and timestamp.
    Commonly used in workflow steps (e.g., verified, cancelled, received).
    """
    status = mongo.BooleanField(default=False)
    user_date = mongo.EmbeddedDocumentField(DateUser, default=DateUser)

    def __str__(self) -> str:
        return "Checked" if self.status else "Pending"


class Product(mongo.Document):
    """
    Core product catalog entry.
    Represents a product with name and owner (e.g., supplier or department).
    """
    id = mongo.IntField(
        primary_key=True,
        default=lambda: id_generator("Product")
    )
    product = mongo.StringField(required=True)          # Product name/description
    product_owner = mongo.StringField(required=True)    # Owner or supplier

    meta = {
        "collection": "product",
        "indexes": ["product", "product_owner"],
    }

    def __str__(self) -> str:
        return f"{self.product} (Owner: {self.product_owner})"


class Car(mongo.Document):
    """
    Represents a vehicle (truck/car) used in loading/unloading operations.
    """
    id = mongo.StringField(
        primary_key=True,
        default=lambda: id_generator("Car")
    )

    driver = mongo.StringField(default="")
    car = mongo.StringField(default="")  # Plate number or car identifier

    meta = {
        "collection": "car",
        "indexes": ["car", "driver"],
    }

    def __str__(self) -> str:
        return f"Car {self.id} | Plate: {self.car or 'N/A'} | Driver: {self.driver or 'N/A'}"