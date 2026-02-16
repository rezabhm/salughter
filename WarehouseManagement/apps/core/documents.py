# apps/core/documents.py
"""
Core shared documents for the ERP system.

This module defines foundational embedded and reference documents used across
all modules, including audit trails, workflow checkpoints, and product catalog.

All models follow enterprise best practices:
- Comprehensive documentation
- Safe string representations
- Performance-optimized indexes
- Consistent structure for maintainability
"""

import mongoengine as mongo
from django.utils import timezone

from utils.id_generator import id_generator


class DateUser(mongo.EmbeddedDocument):
    """
    Embedded document for tracking timestamp and user in audit trails.

    Date is stored as string for compatibility with legacy systems.
    DateTimeField alternative is commented for future migration if needed.
    """
    date = mongo.StringField(default=lambda: str(timezone.now()))
    # Recommended alternative for better querying:
    # date = mongo.DateTimeField(default=timezone.now)
    user = mongo.StringField()

    def __str__(self) -> str:
        return f"{self.date or 'No Date'} by {self.user or 'Unknown User'}"


class CheckStatus(mongo.EmbeddedDocument):
    """
    Embedded document for binary approval/check status with audit trail.

    Commonly used in multi-step workflows (verified, planned, cancelled, etc.).
    """
    status = mongo.BooleanField(default=False)
    user_date = mongo.EmbeddedDocumentField(DateUser, default=DateUser)

    def __str__(self) -> str:
        return "Approved" if self.status else "Pending"


class Product(mongo.Document):
    """
    Core product catalog entry.

    Represents raw materials or finished goods with unique integer ID
    and ownership information. Central reference for all production modules.
    """
    id = mongo.IntField(
        primary_key=True,
        default=lambda: id_generator("Product")
    )
    product = mongo.StringField(
        required=True,
        help_text="Product name or description"
    )
    product_owner = mongo.StringField(
        required=True,
        help_text="Owner/supplier name or identifier"
    )

    meta = {
        "collection": "product",
        "indexes": [
            "product",
            "product_owner",
            {"fields": ["product", "product_owner"]},  # Compound index for common queries
        ],
    }

    def __str__(self) -> str:
        return f"{self.product} (Owner: {self.product_owner}) - ID: {self.id}"
