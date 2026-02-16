# apps/core/documents.py
"""
Core shared documents for the Production service.

This module defines foundational embedded and document models used across
all apps in the Production ERP system, including audit trails, reference data,
vehicles, products, and workflow checkpoints.

All models follow enterprise best practices:
- Comprehensive documentation
- Safe string representations
- Logical indexing for performance
- Consistent naming and structure
"""

import mongoengine as mongo
from django.utils import timezone

from utils.id_generator import id_generator


class DateUser(mongo.EmbeddedDocument):
    """
    Embedded document for tracking creation/modification timestamp and user.

    Used throughout the system for audit purposes. Date is stored as string
    for compatibility (alternative DateTimeField commented for reference).
    """
    date = mongo.StringField(default=lambda: str(timezone.now()))
    # Alternative (recommended for proper datetime queries):
    # date = mongo.DateTimeField(default=timezone.now)
    user = mongo.StringField()

    def __str__(self) -> str:
        return f"{self.date} by {self.user or 'Unknown'}"


class CheckStatus(mongo.EmbeddedDocument):
    """
    Embedded document to track binary approval/check status with audit trail.

    Commonly used in multi-step workflows (verified, received, cancelled, etc.).
    """
    status = mongo.BooleanField(default=False)
    user_date = mongo.EmbeddedDocumentField(DateUser, default=DateUser)

    def __str__(self) -> str:
        return "Approved" if self.status else "Pending"


class ProductInformation(mongo.EmbeddedDocument):
    """
    Embedded document specifying product quantity and weight requirements/delivery.

    Used in orders, production plans, and purchase requests.
    """
    weight = mongo.FloatField(min_value=0)
    number = mongo.IntField(min_value=0)

    def __str__(self) -> str:
        return f"Weight: {self.weight or 0} | Quantity: {self.number or 0}"


class Agriculture(mongo.Document):
    """
    Reference document for agricultural regions or farms.

    Represents geographical sources of raw materials.
    """
    id = mongo.StringField(
        primary_key=True,
        default=lambda: id_generator("Agriculture")
    )
    city = mongo.StringField()
    agriculture = mongo.StringField()  # Farm/region name

    meta = {
        "collection": "agriculture",
        "indexes": ["city", "agriculture"],
    }

    def __str__(self) -> str:
        return f"{self.agriculture or 'Unnamed'} - {self.city or 'Unknown City'}"


class Car(mongo.Document):
    """
    Vehicle document used in transportation and loading operations.

    Represents trucks or delivery vehicles with driver and plate information.
    """
    id = mongo.StringField(
        primary_key=True,
        default=lambda: id_generator("Car")
    )
    driver = mongo.StringField()
    car = mongo.StringField()  # Plate number or vehicle identifier

    meta = {
        "collection": "car",
        "indexes": ["car", "driver"],
    }

    def __str__(self) -> str:
        plate = self.car or "No Plate"
        driver = self.driver or "No Driver"
        return f"{plate} ({driver})"


class Product(mongo.Document):
    """
    Core product catalog entry.

    Represents raw materials or finished goods with numeric identifiers
    (likely linked to external systems or legacy codes).
    """
    id = mongo.StringField(
        primary_key=True,
        default=lambda: id_generator("Product")
    )
    product = mongo.IntField(min_value=0)          # Product code/ID
    product_owner = mongo.IntField(min_value=0)    # Owner/supplier code

    meta = {
        "collection": "product",
        "indexes": ["product", "product_owner"],
    }

    def __str__(self) -> str:
        return f"Product {self.product} (Owner: {self.product_owner})"