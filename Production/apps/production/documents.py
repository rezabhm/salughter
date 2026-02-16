# apps/production/documents.py
"""
Production module documents for slaughterhouse operations.

This module manages the complete production lifecycle including:
- Multi-step vehicle import (7 stages from entrance to final verification)
- Warehouse imports
- Product exports
- Returns from various sources
- Centralized production series with status tracking

Designed for high-volume poultry slaughter and processing with strict
audit trails, verification checkpoints, and loss/transit tracking.
"""

import mongoengine as mongo
from django.utils import timezone

from apps.core.documents import DateUser, Product, ProductInformation, CheckStatus, Agriculture, Car
from utils.id_generator import id_generator


# Controlled choices
PRODUCTION_SERIES_STATUS_CHOICES = (
    ("pending", "Pending"),
    ("started", "Started"),
    ("finished", "Finished"),
)

RETURN_TYPE_CHOICES = (
    ("return_from_sales", "Return from Sales"),
    ("return_from_production", "Return from Production"),
    ("return_from_car", "Return from Vehicle"),
)

SLAUGHTER_TYPE_CHOICES = (
    ("slaughterhouse_delivery", "Slaughterhouse Delivery"),
    ("poultry_farm_door", "Poultry Farm Door"),
)

ORDER_TYPE_CHOICES = (
    ("company", "Company Order"),
    ("purchase_commission_company", "Purchase Commission by Company"),
    ("purchase_commission_owner", "Purchase Commission by Product Owner"),
)


# ====================
# Embedded Step Documents
# ====================

class FirstStepImportCar(mongo.EmbeddedDocument):
    """Step 1: Entrance to slaughterhouse"""
    entrance_to_slaughter = mongo.EmbeddedDocumentField(DateUser)


class SecondStepImportCar(mongo.EmbeddedDocument):
    """Step 2: Initial weighing and cage details"""
    full_weight = mongo.FloatField(min_value=0, default=0.0)
    source_weight = mongo.FloatField(min_value=0, default=0.0)
    cage_number = mongo.IntField(min_value=1, default=1)
    product_number_per_cage = mongo.IntField(min_value=1, default=1)


class ThirdStepImportCar(mongo.EmbeddedDocument):
    """Step 3: Start of production"""
    start_production = mongo.EmbeddedDocumentField(DateUser)


class FourthStepImportCar(mongo.EmbeddedDocument):
    """Step 4: End of production"""
    finish_production = mongo.EmbeddedDocumentField(DateUser)


class FifthStepImportCar(mongo.EmbeddedDocument):
    """Step 5: Final weighing and loss calculation"""
    empty_weight = mongo.FloatField(min_value=0, default=0.0)

    transit_losses_weight = mongo.FloatField(min_value=0, default=0.0)
    transit_losses_number = mongo.IntField(min_value=0, default=0)

    losses_weight = mongo.FloatField(min_value=0, default=0.0)
    losses_number = mongo.IntField(min_value=0, default=0)

    fuel = mongo.FloatField(min_value=0, default=0.0)
    extra_description = mongo.StringField()


class SixthStepImportCar(mongo.EmbeddedDocument):
    """Step 6: Exit from slaughterhouse"""
    exit_from_slaughter = mongo.EmbeddedDocumentField(DateUser)


class SeventhStepImportCar(mongo.EmbeddedDocument):
    """Step 7: Final verification and slaughter count"""
    product_slaughter_number = mongo.IntField(min_value=0, default=1)
    finish = mongo.EmbeddedDocumentField(DateUser)


# ====================
# Main Documents
# ====================

class ProductionSeries(mongo.Document):
    """
    Central production batch/series for slaughter operations.

    Groups all related imports, exports, and returns. Tracks overall
    lifecycle from creation to completion.
    """
    id = mongo.StringField(
        primary_key=True,
        default=lambda: id_generator("ProductionSeries")
    )

    product_owner = mongo.IntField()

    # Audit trail
    create = mongo.EmbeddedDocumentField(DateUser)
    start = mongo.EmbeddedDocumentField(DateUser)
    finish = mongo.EmbeddedDocumentField(DateUser)

    status = mongo.StringField(
        choices=PRODUCTION_SERIES_STATUS_CHOICES,
        default="pending"
    )

    meta = {
        "collection": "production_series",
        "indexes": [
            "product_owner",
            "status",
            {"fields": ["create.date"], "name": "create_date_idx"},
        ],
    }

    def __str__(self) -> str:
        return f"Series {self.id} | {self.get_status_display()} | Owner: {self.product_owner or 'N/A'}"


class ImportProduct(mongo.Document):
    """
    Vehicle-based import through 7-stage slaughter process.

    Core document for live bird intake with detailed weighing,
    loss tracking, and multi-step verification.
    """
    id = mongo.StringField(
        primary_key=True,
        default=lambda: id_generator("ImportProduct")
    )

    level = mongo.IntField(default=1)  # Current step/progress

    # References
    agriculture = mongo.ReferenceField(Agriculture, reverse_delete_rule=mongo.NULLIFY)
    car = mongo.ReferenceField(Car, reverse_delete_rule=mongo.NULLIFY)
    product = mongo.ReferenceField(Product, reverse_delete_rule=mongo.NULLIFY)

    # Order classification
    slaughter_type = mongo.StringField(choices=SLAUGHTER_TYPE_CHOICES, default="slaughterhouse_delivery")
    order_type = mongo.StringField(choices=ORDER_TYPE_CHOICES, default="company")

    # 7-step process
    first_step = mongo.EmbeddedDocumentField(FirstStepImportCar)
    second_step = mongo.EmbeddedDocumentField(SecondStepImportCar)
    third_step = mongo.EmbeddedDocumentField(ThirdStepImportCar)
    fourth_step = mongo.EmbeddedDocumentField(FourthStepImportCar)
    fifth_step = mongo.EmbeddedDocumentField(FifthStepImportCar)
    sixth_step = mongo.EmbeddedDocumentField(SixthStepImportCar)
    seventh_step = mongo.EmbeddedDocumentField(SeventhStepImportCar)

    # Workflow flags
    is_planned = mongo.EmbeddedDocumentField(CheckStatus)
    is_cancelled = mongo.EmbeddedDocumentField(CheckStatus)
    is_verified = mongo.EmbeddedDocumentField(CheckStatus)

    # Audit
    create = mongo.EmbeddedDocumentField(DateUser)

    # Parent series
    production_series = mongo.ReferenceField(
        ProductionSeries,
        reverse_delete_rule=mongo.NULLIFY
    )

    meta = {
        "collection": "import_product",
        "indexes": [
            "level",
            "agriculture",
            "car",
            "product",
            "production_series",
            "slaughter_type",
            "order_type",
            {"fields": ["create.date"], "name": "create_date_idx"},
        ],
    }

    def __str__(self) -> str:
        car_plate = self.car.car if self.car else "No Car"
        return f"Import {self.id} | Level {self.level} | {car_plate} | {self.slaughter_type}"


class ImportProductFromWareHouseProductDescription(mongo.Document):
    """
    Product description reference for warehouse imports.
    """
    id = mongo.StringField(
        primary_key=True,
        default=lambda: id_generator("ImportProductFromWareHouseProductDescription")
    )
    warehouse_unit = mongo.StringField()
    product = mongo.ReferenceField(Product, reverse_delete_rule=mongo.NULLIFY)

    meta = {"collection": "import_from_warehouse_description"}

    def __str__(self) -> str:
        return f"{self.warehouse_unit} - {self.product.product if self.product else 'No Product'}"


class ImportProductFromWareHouse(mongo.Document):
    """
    Warehouse-based import for production.

    Used for internal transfers from storage to production line.
    """
    id = mongo.StringField(
        primary_key=True,
        default=lambda: id_generator("ImportProductFromWareHouse")
    )

    level = mongo.IntField(default=1)

    product_description = mongo.ReferenceField(
        ImportProductFromWareHouseProductDescription,
        reverse_delete_rule=mongo.NULLIFY
    )
    product_information = mongo.EmbeddedDocumentField(ProductInformation)

    # Workflow
    is_verified = mongo.EmbeddedDocumentField(CheckStatus)
    is_planned = mongo.EmbeddedDocumentField(CheckStatus)
    is_cancelled = mongo.EmbeddedDocumentField(CheckStatus)

    # Dates
    create_date = mongo.EmbeddedDocumentField(DateUser)
    production_start_date = mongo.EmbeddedDocumentField(DateUser)
    production_finished_date = mongo.EmbeddedDocumentField(DateUser)

    # Parent
    production_series = mongo.ReferenceField(ProductionSeries, reverse_delete_rule=mongo.NULLIFY)

    meta = {
        "collection": "import_product_from_warehouse",
        "indexes": [
            "level",
            "product_description",
            "production_series",
            {"fields": ["create_date.date"], "name": "create_date_idx"},
        ],
    }

    def __str__(self) -> str:
        unit = self.product_description.warehouse_unit if self.product_description else "Unknown"
        return f"Warehouse Import {self.id} | {unit} | Level {self.level}"


class ExportProduct(mongo.Document):
    """
    Exported product from production.

    Represents finished goods delivered to units or customers.
    """
    id = mongo.StringField(
        primary_key=True,
        default=lambda: id_generator("ExportProduct")
    )

    product = mongo.StringField()  # Or ReferenceField if needed
    receiver_delivery_unit = mongo.StringField()

    product_information = mongo.EmbeddedDocumentField(ProductInformation)

    create = mongo.EmbeddedDocumentField(DateUser)
    is_verified_by_receiver_delivery_unit_user = mongo.EmbeddedDocumentField(CheckStatus)

    production_series = mongo.ReferenceField(ProductionSeries, reverse_delete_rule=mongo.NULLIFY)

    meta = {
        "collection": "export_product",
        "indexes": [
            "receiver_delivery_unit",
            "production_series",
            {"fields": ["create.date"], "name": "create_date_idx"},
        ],
    }

    def __str__(self) -> str:
        return f"Export {self.id} | To: {self.receiver_delivery_unit} | Verified: {self.is_verified_by_receiver_delivery_unit_user.status if self.is_verified_by_receiver_delivery_unit_user else False}"


class ReturnProduct(mongo.Document):
    """
    Returned product to production.

    Handles returns with usability and repackaging assessment.
    """
    id = mongo.StringField(
        primary_key=True,
        default=lambda: id_generator("ReturnProduct")
    )

    receiver_delivery_unit = mongo.StringField()
    product = mongo.ReferenceField(Product, reverse_delete_rule=mongo.NULLIFY)
    product_information = mongo.EmbeddedDocumentField(ProductInformation)

    return_type = mongo.StringField(
        choices=RETURN_TYPE_CHOICES,
        default="return_from_production"
    )

    create = mongo.EmbeddedDocumentField(DateUser)
    verified = mongo.EmbeddedDocumentField(CheckStatus)

    is_useful = mongo.BooleanField(default=True)
    is_repack = mongo.BooleanField(default=False)

    production_series = mongo.ReferenceField(ProductionSeries, reverse_delete_rule=mongo.NULLIFY)

    meta = {
        "collection": "return_product",
        "indexes": [
            "return_type",
            "is_useful",
            "is_repack",
            "production_series",
            {"fields": ["create.date"], "name": "create_date_idx"},
        ],
    }

    def __str__(self) -> str:
        return f"Return {self.id} | {self.get_return_type_display()} | {'Useful' if self.is_useful else 'Not Useful'}"