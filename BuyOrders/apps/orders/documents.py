# app/orders/documents.py
import mongoengine as mongo

from apps.core.documents import DateUser, CheckStatus
from utils.id_generator import id_generator


PURCHASE_STATUS_CHOICES = (
    "pending for approved by financial department",
    "pending for approved by purchaser",
    "pending for purchased",
    "pending for received",
    "add to factor",
    "done",
    "rejected by financial",
    "rejected by purchaser",
    "purchased failed",
    "received failed",
    "cancelled",
)


class BankAccount(mongo.Document):
    """
    Bank account details for payments (company or sellers).
    """
    id = mongo.StringField(primary_key=True, default=lambda: id_generator("bank_account"))
    owner_name = mongo.StringField(required=True)
    account_number = mongo.StringField(required=True, unique=True)

    meta = {
        "collection": "bank_account",
        "indexes": ["account_number"],
    }

    def __str__(self) -> str:
        return f"{self.owner_name} - {self.account_number}"


class Seller(mongo.Document):
    """
    Supplier/Seller information.
    """
    id = mongo.StringField(primary_key=True, default=lambda: id_generator("Seller"))
    name = mongo.StringField(required=True)
    bank_account = mongo.ReferenceField(BankAccount)  # For payments

    meta = {
        "collection": "seller",
        "indexes": ["name"],
    }

    def __str__(self) -> str:
        return self.name


class ProductInformation(mongo.Document):
    """
    Product details for a purchase request.
    """
    id = mongo.StringField(primary_key=True, default=lambda: id_generator("ProductInformation"))
    product_name = mongo.StringField(required=True)
    quantity = mongo.IntField(required=True, min_value=1)
    unit = mongo.StringField(required=True)

    meta = {
        "collection": "product_information",
        "indexes": ["product_name"],
    }

    def __str__(self) -> str:
        return f"{self.product_name} - {self.quantity} {self.unit}"


class PurchaseOrder(mongo.Document):
    """
    Purchase request with multistep approval and execution workflow.
    """
    id = mongo.StringField(primary_key=True, default=lambda: id_generator("PurchaseOrder"))
    status = mongo.StringField(
        choices=PURCHASE_STATUS_CHOICES,
        default="pending for approved by financial department"
    )

    product = mongo.ReferenceField(ProductInformation)
    required_deadline = mongo.StringField()
    estimated_price = mongo.IntField(min_value=0)

    created_at = mongo.EmbeddedDocumentField(DateUser, required=True, default=DateUser)

    approved_by_finance = mongo.EmbeddedDocumentField(CheckStatus, default=CheckStatus)
    approved_by_purchaser = mongo.EmbeddedDocumentField(CheckStatus, default=CheckStatus)
    purchased = mongo.EmbeddedDocumentField(CheckStatus, default=CheckStatus)
    received = mongo.EmbeddedDocumentField(CheckStatus, default=CheckStatus)
    cancelled = mongo.EmbeddedDocumentField(CheckStatus, default=CheckStatus)
    done = mongo.EmbeddedDocumentField(CheckStatus, default=CheckStatus)

    final_price = mongo.IntField(min_value=0)
    planned_purchase_date = mongo.StringField()
    have_factor = mongo.BooleanField(default=False)

    meta = {
        "collection": "purchase_order",
        "indexes": [
            "product",
            "status",
            {"fields": ["created_at.date"], "name": "created_date_idx"},
        ],
    }

    def __str__(self) -> str:
        product_name = self.product.product_name if self.product else "No Product"
        return f"PurchaseOrder {self.id} | {product_name} | {self.status}"


class Invoice(mongo.Document):
    """
    Invoice received from a seller, linked to one or more purchase orders.
    """
    id = mongo.StringField(primary_key=True, default=lambda: id_generator("Invoice"))
    created_at = mongo.EmbeddedDocumentField(DateUser, required=True, default=DateUser)
    purchase_date = mongo.StringField(required=True)
    invoice_number = mongo.StringField(required=True, unique=True)
    title = mongo.StringField(required=True)
    description = mongo.StringField(default="")
    seller = mongo.ReferenceField(Seller)
    is_paid = mongo.BooleanField(default=False)

    product_list = mongo.ListField(mongo.ReferenceField(PurchaseOrder))

    meta = {
        "collection": "invoice",
        "indexes": ["invoice_number", "seller", "is_paid"],
    }

    def __str__(self) -> str:
        return f"Invoice {self.invoice_number} | {self.title} | {'Paid' if self.is_paid else 'Unpaid'}"


class Payment(mongo.Document):
    """
    Financial payment record linked to an invoice.
    """
    id = mongo.StringField(primary_key=True, default=lambda: id_generator("Payment"))
    created_at = mongo.EmbeddedDocumentField(DateUser, required=True, default=DateUser)

    amount = mongo.IntField(required=True, min_value=1)
    payment_type = mongo.StringField(required=True)
    from_account = mongo.ReferenceField(BankAccount)
    to_account = mongo.ReferenceField(BankAccount)
    payment_description = mongo.StringField(default="")

    invoice = mongo.ReferenceField(Invoice)

    meta = {
        "collection": "payment",
        "indexes": ["invoice", {"fields": ["created_at.date"], "name": "payment_date_idx"}],
    }

    def __str__(self) -> str:
        return f"Payment {self.id} | {self.amount} | {self.payment_type}"
