# apps/warehouse/documents.py
"""
Warehouse and inventory management documents.

This module handles stock tracking, shelf life management, and inventory
transactions across production and sales warehouses. Designed for
perishable goods (poultry/meat) with strict quantity, weight, and expiry control.

Key features:
- Dual quantity tracking (weight + count) with pricing basis flag
- Shelf life and perishability management
- Full transaction history (import/export) with verification
- Multi-warehouse support with activation status
"""

import mongoengine as mongo
from django.utils import timezone

from apps.core.documents import Product, DateUser, CheckStatus
from utils.id_generator import id_generator


class Quantity(mongo.EmbeddedDocument):
    """
    Embedded document for dual quantity tracking.

    Supports both weight-based and count-based inventory with explicit basis flag.
    """
    weight = mongo.FloatField(min_value=0, default=0.0)
    number = mongo.IntField(min_value=0, default=0)
    is_weight_base = mongo.BooleanField(default=True)

    def __str__(self) -> str:
        basis = "Weight" if self.is_weight_base else "Count"
        return f"{self.weight} kg / {self.number} units ({basis}-based)"


class ShelfLife(mongo.EmbeddedDocument):
    """
    Embedded document for product shelf life and expiry tracking.

    Currently uses string dates for compatibility.
    DateTimeField alternative commented for future enhancement.
    """
    production_date = mongo.StringField()
    expire_date = mongo.StringField()
    # Recommended for better querying:
    # production_date = mongo.DateTimeField()
    # expire_date = mongo.DateTimeField()
    is_perishable = mongo.BooleanField(default=True)

    def __str__(self) -> str:
        if self.is_perishable:
            return f"Prod: {self.production_date or 'N/A'} | Exp: {self.expire_date or 'N/A'} (Perishable)"
        return "Non-perishable"


class Warehouse(mongo.Document):
    """
    Warehouse/storage facility reference.

    Supports multiple warehouses with activation status and production designation.
    """
    id = mongo.StringField(
        primary_key=True,
        default=lambda: id_generator("Warehouse")
    )
    name = mongo.StringField(required=True, unique=True)
    is_active = mongo.BooleanField(default=True)
    description = mongo.StringField()
    is_production_warehouse = mongo.BooleanField(default=True)

    # Audit trail - user should be set in view/serializer
    create_date = mongo.EmbeddedDocumentField(DateUser)

    meta = {
        "collection": "warehouse",
        "indexes": [
            "name",
            "is_active",
            "is_production_warehouse",
            {"fields": ["create_date.date"], "name": "create_date_idx"},
        ],
    }

    def __str__(self) -> str:
        status = "Active" if self.is_active else "Inactive"
        type_ = "Production" if self.is_production_warehouse else "Storage"
        return f"{self.name} ({type_} - {status})"


class Inventory(mongo.Document):
    """
    Current stock level for a specific product in a warehouse.

    Tracks quantity and shelf life for perishable goods.
    """
    id = mongo.StringField(
        primary_key=True,
        default=lambda: id_generator("Inventory")
    )

    product = mongo.ReferenceField(Product, reverse_delete_rule=mongo.NULLIFY, required=True)
    shelf_life = mongo.EmbeddedDocumentField(ShelfLife, required=True)
    quantity = mongo.EmbeddedDocumentField(Quantity, default=Quantity)
    warehouse = mongo.ReferenceField(Warehouse, reverse_delete_rule=mongo.NULLIFY, required=True)

    meta = {
        "collection": "inventory",
        "indexes": [
            "product",
            "warehouse",
            {"fields": ["product", "warehouse"]},  # Unique compound index recommended in logic
            "shelf_life.expire_date",
            "shelf_life.is_perishable",
        ],
        "index_together": [["product", "warehouse"]],  # For uniqueness enforcement in code
    }

    def __str__(self) -> str:
        warehouse_name = self.warehouse.name if self.warehouse else "Unknown"
        product_name = self.product.product if self.product else "Unknown Product"
        return f"{product_name} @ {warehouse_name} | {self.quantity}"


class Transaction(mongo.Document):
    """
    Inventory transaction log (import/export).

    Full audit trail for all stock movements with verification workflow.
    """
    id = mongo.StringField(
        primary_key=True,
        default=lambda: id_generator("Transaction")
    )

    quantity = mongo.EmbeddedDocumentField(Quantity, required=True)
    is_verified = mongo.EmbeddedDocumentField(CheckStatus)
    create_date = mongo.EmbeddedDocumentField(DateUser)

    is_import = mongo.BooleanField(default=True)  # True = import, False = export
    inventory = mongo.ReferenceField(Inventory, reverse_delete_rule=mongo.CASCADE, required=True)
    storage_location = mongo.StringField()
    description = mongo.StringField()

    meta = {
        "collection": "transaction",
        "indexes": [
            "inventory",
            "is_import",
            "is_verified.status",
            {"fields": ["create_date.date"], "name": "create_date_idx"},
            {"fields": ["-create_date.date"]},  # Most recent first
        ],
        "ordering": ["-create_date.date"],
    }

    def __str__(self) -> str:
        direction = "Import" if self.is_import else "Export"
        verified = "Verified" if self.is_verified and self.is_verified.status else "Pending"
        return f"{direction} {self.quantity} | {verified} | {self.create_date}"