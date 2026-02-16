# apps/poultry_cutting/documents.py
"""
Poultry Cutting Production module documents.

This module manages the complete lifecycle of poultry cutting production series,
including imports (raw materials), exports (finished products), and returns
(from sales, production, or vehicles). Designed for high-volume meat processing
operations with strict audit trails and multi-step verification.

Key features:
- Hierarchical structure centered around PoultryCuttingProductionSeries
- Multi-stage workflow with status tracking
- Detailed import/export/return categorization
- Comprehensive audit and verification checkpoints
- Controlled choices for consistency and data integrity
"""

import mongoengine as mongo

from apps.core.documents import DateUser, Product, ProductInformation, CheckStatus
from utils.id_generator import id_generator


# Controlled choices for production series status
PRODUCTION_SERIES_STATUS_CHOICES = (
    ("pending", "Pending"),
    ("started", "Started"),
    ("finished", "Finished"),
)

# Return type classification
RETURN_TYPE_CHOICES = (
    ("return_from_sales", "Return from Sales"),
    ("return_from_production", "Return from Production"),
    ("return_from_car", "Return from Vehicle"),
)


class PoultryCuttingProductionSeries(mongo.Document):
    """
    Main production series for poultry cutting operations.

    Represents a single production batch/run with start/finish timestamps
    and overall status. Acts as the parent container for all related
    import, export, and return records.
    """
    id = mongo.StringField(
        primary_key=True,
        default=lambda: id_generator("PoultryCuttingProductionSeries")
    )

    # Owner/supplier identifier
    product_owner = mongo.StringField()

    # Audit trail
    create = mongo.EmbeddedDocumentField(DateUser, default=DateUser)
    start = mongo.EmbeddedDocumentField(DateUser)
    finished = mongo.EmbeddedDocumentField(DateUser)

    # Current workflow status
    status = mongo.StringField(
        choices=PRODUCTION_SERIES_STATUS_CHOICES,
        default="pending"
    )

    meta = {
        "collection": "poultry_cutting_production_series",
        "indexes": [
            "product_owner",
            "status",
            {"fields": ["create.date"], "name": "create_date_idx"},
            {"fields": ["start.date"], "name": "start_date_idx"},
        ],
        "ordering": ["-create.date"],
    }

    def __str__(self) -> str:
        return f"Series {self.id} | {self.get_status_display()} | Owner: {self.product_owner or 'N/A'}"


class PoultryCuttingImportProduct(mongo.Document):
    """
    Imported raw material for poultry cutting production.

    Tracks incoming products (e.g., whole birds) with dispatch verification
    and production status.
    """
    id = mongo.StringField(
        primary_key=True,
        default=lambda: id_generator("PoultryCuttingImportProduct")
    )

    # Product reference and quantity details
    product = mongo.ReferenceField(Product, reverse_delete_rule=mongo.NULLIFY)
    product_information = mongo.EmbeddedDocumentField(ProductInformation)

    # Current production status (mirrors series but per-item)
    production_status = mongo.StringField(
        choices=PRODUCTION_SERIES_STATUS_CHOICES,
        default="pending"
    )

    # Dispatch and verification
    dispatch_unit = mongo.StringField()
    dispatch = mongo.EmbeddedDocumentField(CheckStatus)
    verified = mongo.EmbeddedDocumentField(CheckStatus)
    cancelled = mongo.EmbeddedDocumentField(CheckStatus)

    # Audit
    create_date = mongo.EmbeddedDocumentField(DateUser, default=DateUser)

    # Parent series link
    poultry_cutting_production_series = mongo.ReferenceField(
        PoultryCuttingProductionSeries,
        reverse_delete_rule=mongo.NULLIFY
    )

    meta = {
        "collection": "poultry_cutting_import_product",
        "indexes": [
            "product",
            "production_status",
            "poultry_cutting_production_series",
            {"fields": ["create_date.date"], "name": "create_date_idx"},
        ],
    }

    def __str__(self) -> str:
        product_name = self.product.product if self.product else "Unknown"
        return f"Import {self.id} | {product_name} | {self.production_status.title()}"


class PoultryCuttingExportProduct(mongo.Document):
    """
    Exported finished product from poultry cutting.

    Represents cut portions or packaged products ready for delivery/sale.
    """
    id = mongo.StringField(
        primary_key=True,
        default=lambda: id_generator("PoultryCuttingExportProduct")
    )

    product = mongo.ReferenceField(Product, reverse_delete_rule=mongo.NULLIFY)
    product_information = mongo.EmbeddedDocumentField(ProductInformation)

    receiver_delivery_unit = mongo.StringField()

    # Audit and verification
    create = mongo.EmbeddedDocumentField(DateUser, default=DateUser)
    verified = mongo.EmbeddedDocumentField(CheckStatus)

    # Parent series
    poultry_cutting_production_series = mongo.ReferenceField(
        PoultryCuttingProductionSeries,
        reverse_delete_rule=mongo.NULLIFY
    )

    meta = {
        "collection": "poultry_cutting_export_product",
        "indexes": [
            "product",
            "poultry_cutting_production_series",
            {"fields": ["create.date"], "name": "create_date_idx"},
        ],
    }

    def __str__(self) -> str:
        product_name = self.product.product if self.product else "Unknown"
        return f"Export {self.id} | {product_name} | To: {self.receiver_delivery_unit or 'N/A'}"


class PoultryCuttingReturnProduct(mongo.Document):
    """
    Returned product in poultry cutting process.

    Handles returns from various sources (sales, production, vehicles)
    with usability assessment and repackaging options.
    """
    id = mongo.StringField(
        primary_key=True,
        default=lambda: id_generator("PoultryCuttingReturnProduct")
    )

    product = mongo.ReferenceField(Product, reverse_delete_rule=mongo.NULLIFY)
    product_information = mongo.EmbeddedDocumentField(ProductInformation)

    return_type = mongo.StringField(
        choices=RETURN_TYPE_CHOICES,
        default="return_from_production"
    )

    # Audit and verification
    create = mongo.EmbeddedDocumentField(DateUser, default=DateUser)
    verified = mongo.EmbeddedDocumentField(CheckStatus)

    # Quality and processing flags
    is_useful = mongo.BooleanField(default=True)
    is_repack = mongo.BooleanField(default=False)
    is_verified_by_receiver_delivery_unit_user = mongo.BooleanField(default=False)
    receiver_delivery_unit = mongo.StringField()

    # Parent series
    poultry_cutting_production_series = mongo.ReferenceField(
        PoultryCuttingProductionSeries,
        reverse_delete_rule=mongo.NULLIFY
    )

    meta = {
        "collection": "poultry_cutting_return_product",
        "indexes": [
            "product",
            "return_type",
            "is_useful",
            "poultry_cutting_production_series",
            {"fields": ["create.date"], "name": "create_date_idx"},
        ],
    }

    def __str__(self) -> str:
        product_name = self.product.product if self.product else "Unknown"
        return f"Return {self.id} | {product_name} | {self.get_return_type_display()} | {'Useful' if self.is_useful else 'Not Useful'}"