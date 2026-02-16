# app/core/documents.py
import mongoengine as mongo
from django.utils import timezone

from utils.id_generator import id_generator


class DateUser(mongo.EmbeddedDocument):
    """
    Embedded document to track creation/modification metadata.
    Records the user who performed an action and the exact timestamp.
    """
    date = mongo.DateTimeField(default=lambda: timezone.now().isoformat())  # Timestamp of the action
    user = mongo.StringField(required=True)           # Username who performed the action

    meta = {
        "allow_inheritance": True,
    }

    def __str__(self) -> str:
        return f"{self.user} on {self.date}"


class CheckStatus(mongo.EmbeddedDocument):
    """
    Embedded document for tracking workflow approval/check steps.
    Used for multistep processes like verification, receiving, approval, etc.
    """
    user_date = mongo.EmbeddedDocumentField(DateUser, default=DateUser)
    status = mongo.BooleanField(default=False)       # True = completed/approved, False = pending/not done
    description = mongo.StringField(default="")      # Optional explanation or rejection reason

    meta = {
        "allow_inheritance": True,
    }

    def __str__(self) -> str:
        status_text = "Approved" if self.status else "Pending/Rejected"
        return f"{status_text} by {self.user_date.user} on {self.user_date.date}"


class Car(mongo.Document):
    """
    Represents a vehicle (truck/car) used for transportation in production/delivery.
    """
    id = mongo.StringField(primary_key=True, default=lambda: id_generator("Car"))
    car = mongo.StringField(required=True)           # Car plate, model, or identifier
    driver = mongo.StringField()                     # Driver's name (optional)

    meta = {
        "collection": "car",
        "indexes": ["car", "driver"],
    }

    def __str__(self) -> str:
        return f"Car: {self.car} | Driver: {self.driver or 'Not Assigned'}"


class OrderProductInformation(mongo.Document):
    """
    Stores core information about a product order, including origin, owner, and type.
    Linked to production orders.
    """
    id = mongo.StringField(
        primary_key=True, default=lambda: id_generator("OrderProductInformation")
    )
    agriculture = mongo.StringField(required=True)      # Farm or agriculture source
    product_owner = mongo.StringField(required=True)    # Owner of the product
    slaughter_type = mongo.StringField(required=True, choices=(
        ('Slaughterhouse delivery', 'Slaughterhouse delivery'),
        ('Poultry farm door', 'Poultry farm door')
    ))
    order_type = mongo.StringField(required=True, choices=(
        ('company', 'company'),
        ('Purchase commission by the company', 'Purchase commission by the company'),
        ('Purchase commission by the product owner', 'Purchase commission by the product owner'),
    ))
    product = mongo.StringField(required=True)          # Product name/type

    meta = {
        "collection": "order_product_information",
        "indexes": ["agriculture", "product_owner", "product"],
    }

    def __str__(self) -> str:
        return f"{self.product} from {self.agriculture} ({self.product_owner})"


class Price(mongo.EmbeddedDocument):
    """
    Embedded pricing details for orders, including unit price and additional costs.
    """
    purchase_price_per_unit = mongo.FloatField(min_value=0)      # Price per unit/kg
    cost_price = mongo.FloatField(default=0.0, min_value=0)     # Additional internal costs
    transportation_price = mongo.FloatField(default=0.0, min_value=0)  # Transport cost

    meta = {
        "allow_inheritance": True,
    }

    def __str__(self) -> str:
        return f"Unit: {self.purchase_price_per_unit} | Cost: {self.cost_price} | Transport: {self.transportation_price}"