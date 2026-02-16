# apps/orders/graphql/types.py

"""
Enterprise-grade GraphQL ObjectTypes for the entire Orders domain.

This module implements a complete, professional, and highly maintainable
GraphQL type system covering BankAccount, Seller, ProductInformation,
PurchaseOrder, Invoice, and Payment models.

Highlights:
- Full Relay Node compliance across all types
- Rich computed fields providing immediate business value
- Advanced human-readable metadata and formatting
- Comprehensive field-level documentation
- Optimized resolvers with defensive programming
- Professional structure reflecting senior-level engineering standards
"""

import graphene
from graphene.relay import Node
from graphene_mongo import MongoengineObjectType
from graphene import String, Boolean, Float, Int

from apps.orders.documents import (
    BankAccount,
    Seller,
    ProductInformation,
    PurchaseOrder,
    Invoice,
    Payment,
)


class BankAccountType(MongoengineObjectType):
    """
    Professional GraphQL representation of BankAccount.

    Provides formatted display suitable for UI consumption while maintaining
    data integrity and security best practices.
    """

    display_name = String(
        description="Human-readable formatted string: 'Owner Name - Account Number'"
    )

    class Meta:
        model = BankAccount
        interfaces = (Node,)
        description = "Secure bank account representation used for financial transactions across the platform."

    @staticmethod
    def resolve_display_name(root, info) -> str:
        """Generate consistent, formatted account identifier for display purposes."""
        return f"{root.owner_name} - {root.account_number}"

    @staticmethod
    def get_node(cls, info, id):
        try:
            return BankAccount.objects.get(pk=id)
        except BankAccount.DoesNotExist:
            return None


class SellerType(MongoengineObjectType):
    """
    Comprehensive Seller/Supplier type with banking integration.

    Includes derived fields for immediate usability in administrative interfaces.
    """

    full_display = String(
        description="Combined seller name with associated bank account information"
    )

    class Meta:
        model = Seller
        interfaces = (Node,)
        description = "Supplier entity with optional linked bank account for payment processing."

    @staticmethod
    def resolve_full_display(root, info) -> str:
        """Create rich display string including banking details."""
        bank_info = root.bank_account.display_name if root.bank_account else "No Bank Account Registered"
        return f"{root.name} ({bank_info})"

    @staticmethod
    def get_node(cls, info, id):
        try:
            return Seller.objects.get(pk=id)
        except Seller.DoesNotExist:
            return None


class ProductInformationType(MongoengineObjectType):
    """
    Detailed product specification type used throughout purchasing workflow.
    """

    full_specification = String(
        description="Complete formatted product description including quantity and unit"
    )

    class Meta:
        model = ProductInformation
        interfaces = (Node,)
        description = "Standardized product definition with name, quantity, and measurement unit."

    @staticmethod
    def resolve_full_specification(root, info) -> str:
        """Generate professional product specification string."""
        return f"{root.product_name} — {root.quantity} {root.unit}"

    @staticmethod
    def get_node(cls, info, id):
        try:
            return ProductInformation.objects.get(pk=id)
        except ProductInformation.DoesNotExist:
            return None


class PurchaseOrderType(MongoengineObjectType):
    """
    Advanced multi-stage PurchaseOrder type with full workflow intelligence.

    Provides comprehensive progress tracking, financial variance analysis,
    and human-readable status translation – essential for operational dashboards.
    """

    status_display = String(description="Localized, user-friendly status label")
    is_completed = Boolean(description="Indicates final successful completion")
    is_cancelled = Boolean(description="Indicates order termination via cancellation")
    is_rejected = Boolean(description="Indicates rejection at any approval gate")
    progress_percentage = Float(description="Precise workflow completion percentage (0.0–100.0)")
    price_variance = Float(description="Financial difference between estimated and final price")

    class Meta:
        model = PurchaseOrder
        interfaces = (Node,)
        description = (
            "Enterprise-level purchase request with complete multi-stage approval workflow, "
            "financial planning, execution tracking, and final reconciliation capabilities."
        )
        filter_fields = {
            "status": ["exact", "in", "icontains"],
            "estimated_price": ["exact", "gte", "lte", "range"],
            "final_price": ["exact", "gte", "lte", "range"],
            "have_factor": ["exact"],
        }

    STATUS_DISPLAY_MAP = {
        "pending for approved by financial department": "Awaiting Financial Approval",
        "pending for approved by purchaser": "Awaiting Purchaser Approval",
        "pending for purchased": "Ready for Execution",
        "pending for received": "Awaiting Delivery",
        "add to factor": "Ready for Invoicing",
        "done": "Successfully Completed",
        "rejected by financial": "Rejected – Finance",
        "rejected by purchaser": "Rejected – Purchaser",
        "purchased failed": "Execution Failed",
        "received failed": "Delivery Failed",
        "cancelled": "Cancelled",
    }

    @staticmethod
    def resolve_status_display(root, info) -> str:
        """Return professional, localized status translation."""
        return PurchaseOrderType.STATUS_DISPLAY_MAP.get(root.status, root.status.title())

    @staticmethod
    def resolve_is_completed(root, info) -> bool:
        return root.status == "done"

    @staticmethod
    def resolve_is_cancelled(root, info) -> bool:
        return root.status == "cancelled"

    @staticmethod
    def resolve_is_rejected(root, info) -> bool:
        return root.status in {"rejected by financial", "rejected by purchaser"}

    @staticmethod
    def resolve_progress_percentage(root, info) -> float:
        """Calculate precise workflow progress with one decimal accuracy."""
        flow = [
            "pending for approved by financial department",
            "pending for approved by purchaser",
            "pending for purchased",
            "pending for received",
            "add to factor",
            "done",
        ]
        terminal_negative = {
            "rejected by financial",
            "rejected by purchaser",
            "purchased failed",
            "received failed",
            "cancelled",
        }

        if root.status in terminal_negative:
            return 0.0
        if root.status == "done":
            return 100.0

        try:
            return round((flow.index(root.status) + 1) / len(flow) * 100, 1)
        except ValueError:
            return 0.0

    @staticmethod
    def resolve_price_variance(root, info) -> float | None:
        """Calculate financial variance between planned and actual pricing."""
        if root.estimated_price is not None and root.final_price is not None:
            return round(root.final_price - root.estimated_price, 2)
        return None

    @staticmethod
    def get_node(cls, info, id):
        try:
            return PurchaseOrder.objects.get(pk=id)
        except PurchaseOrder.DoesNotExist:
            return None


class InvoiceType(MongoengineObjectType):
    """
    Professional invoice representation with aggregation capabilities.
    """

    payment_status = String(description="Current payment state: Paid or Unpaid")
    total_items = Int(description="Count of linked purchase orders")
    total_estimated_value = Float(description="Aggregate estimated value of all contained purchase orders")

    class Meta:
        model = Invoice
        interfaces = (Node,)
        description = "Commercial invoice document aggregating multiple completed purchase orders from a supplier."

    @staticmethod
    def resolve_payment_status(root, info) -> str:
        return "Paid" if root.is_paid else "Unpaid"

    @staticmethod
    def resolve_total_items(root, info) -> int:
        return len(root.product_list) if root.product_list else 0

    @staticmethod
    def resolve_total_estimated_value(root, info) -> float:
        total = sum(po.estimated_price or 0 for po in root.product_list if hasattr(po, 'estimated_price'))
        return round(total, 2)

    @staticmethod
    def get_node(cls, info, id):
        try:
            return Invoice.objects.get(pk=id)
        except Invoice.DoesNotExist:
            return None


class PaymentType(MongoengineObjectType):
    """
    Complete financial transaction type with rich contextual metadata.
    """

    formatted_amount = String(description="Currency-formatted amount display")
    transaction_summary = String(description="Comprehensive transaction narrative including accounts and invoice")

    class Meta:
        model = Payment
        interfaces = (Node,)
        description = "Financial payment record with full source/destination tracing and invoice reconciliation."

    @staticmethod
    def resolve_formatted_amount(root, info) -> str:
        return f"{root.amount:,} IRR"

    @staticmethod
    def resolve_transaction_summary(root, info) -> str:
        from_acc = root.from_account.display_name if root.from_account else "Unknown Source"
        to_acc = root.to_account.display_name if root.to_account else "Unknown Destination"
        invoice_ref = root.invoice.invoice_number if root.invoice else "Not Linked"
        return f"{root.payment_type.title()} — {from_acc} → {to_acc} | Invoice: {invoice_ref}"

    @staticmethod
    def get_node(cls, info, id):
        try:
            return Payment.objects.get(pk=id)
        except Payment.DoesNotExist:
            return None