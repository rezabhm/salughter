# app/loading/documents.py
import mongoengine as mongo

from utils.id_generator import id_generator
from apps.core.documents import Product, DateUser, CheckStatus, Car


TRUCK_LOADING_LEVEL_CHOICES = (
    ("entrance", "entrance"),
    ("first_weighting", "first_weighting"),
    ("last_weighting", "last_weighting"),
    ("exit", "exit"),
    ("cancel", "cancel"),
)


class CarWeight(mongo.EmbeddedDocument):
    """
    Embedded document to record a single weighing event for a truck.
    """
    id = mongo.StringField(
        primary_key=True,
        default=lambda: id_generator("CarWeight")
    )
    weight = mongo.FloatField(min_value=0)
    date = mongo.EmbeddedDocumentField(DateUser)

    def __str__(self) -> str:
        return f"Weight: {self.weight} kg | {self.date}"


class TruckLoading(mongo.Document):
    """
    Main document for truck loading/unloading process.
    Tracks the full lifecycle: entrance → first weighing → loading → last weighing → exit.
    """
    id = mongo.StringField(
        primary_key=True,
        default=lambda: id_generator("TruckLoading")
    )

    car = mongo.ReferenceField(Car, reverse_delete_rule=mongo.NULLIFY)

    # Creation and current level in workflow
    create_at = mongo.EmbeddedDocumentField(DateUser)
    level = mongo.StringField(
        choices=TRUCK_LOADING_LEVEL_CHOICES,
        default="entrance"
    )

    # Weight records
    first_weight = mongo.EmbeddedDocumentField(CarWeight)
    last_weight = mongo.EmbeddedDocumentField(CarWeight)

    # Additional details
    buyer = mongo.StringField()
    entrance_date = mongo.EmbeddedDocumentField(DateUser)
    exit_date = mongo.EmbeddedDocumentField(DateUser)
    is_cancelled = mongo.EmbeddedDocumentField(CheckStatus)

    meta = {
        "collection": "truck_loading",
        "indexes": [
            "car",
            "level",
            {"fields": ["create_at.date"], "name": "create_date_idx"},
            {"fields": ["entrance_date.date"], "name": "entrance_date_idx"},
        ],
    }

    def __str__(self) -> str:
        return f"TruckLoading {self.id} | Car: {self.car} | Level: {self.level}"


class LoadedProduct(mongo.Document):
    """
    Represents a product being loaded onto a truck.
    Linked to a specific TruckLoading instance.
    """
    id = mongo.StringField(
        primary_key=True,
        default=lambda: id_generator("LoadedProduct")
    )

    product = mongo.ReferenceField(Product, reverse_delete_rule=mongo.NULLIFY)
    created = mongo.EmbeddedDocumentField(DateUser)
    price = mongo.IntField(min_value=0)
    car = mongo.ReferenceField(TruckLoading, reverse_delete_rule=mongo.CASCADE)
    is_weight_base = mongo.BooleanField(default=True)  # Pricing based on weight vs count

    meta = {
        "collection": "loaded_product",
        "indexes": ["product", "car"],
    }

    def __str__(self) -> str:
        product_name = self.product.product if self.product else "Unknown"
        return f"LoadedProduct {self.id} | {product_name} | Price: {self.price}"


class LoadedProductItem(mongo.Document):
    """
    Detailed quantity breakdown for a LoadedProduct.
    Can represent multiple batches or measurements.
    """
    id = mongo.StringField(
        primary_key=True,
        default=lambda: id_generator("LoadedProductItem")
    )

    weight = mongo.IntField(required=True, min_value=0)
    number = mongo.IntField(required=True, min_value=0)

    loaded_product = mongo.ReferenceField(
        LoadedProduct,
        required=True,
        reverse_delete_rule=mongo.CASCADE
    )

    meta = {
        "collection": "loaded_product_item",
        "indexes": ["loaded_product"],
    }

    def __str__(self) -> str:
        return f"Item {self.id} | Weight: {self.weight} | Count: {self.number}"