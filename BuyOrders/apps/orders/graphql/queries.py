# apps/orders/graphql/queries.py

"""
Enterprise-level GraphQL query layer for the complete Orders domain.

Implements sophisticated querying capabilities across all financial and purchasing entities
with advanced filtering, nested lookups, range queries, and business-specific logic.
Designed for large-scale applications requiring complex data retrieval patterns.
"""

import graphene
from graphene import Int, Boolean

from apps.orders.graphql.types import (
    BankAccountType,
    SellerType,
    ProductInformationType,
    PurchaseOrderType,
    InvoiceType,
    PaymentType,
)
from apps.orders.documents import (
    BankAccount,
    Seller,
    ProductInformation,
    PurchaseOrder,
    Invoice,
    Payment,
)


class OrdersQuery(graphene.ObjectType):
    """
    Centralized query root for all Orders module entities.

    Provides unified access to bank accounts, suppliers, products,
    purchase orders, invoices, and payments with professional-grade filtering.
    """

    # ====================
    # Bank Accounts
    # ====================

    all_bank_accounts = graphene.List(
        BankAccountType,
        owner_name=graphene.String(description="Partial case-insensitive owner name search"),
        account_number=graphene.String(description="Partial case-insensitive account number search"),
        description="Retrieve bank accounts with flexible search capabilities"
    )

    # ====================
    # Sellers / Suppliers
    # ====================

    all_sellers = graphene.List(
        SellerType,
        name=graphene.String(description="Partial case-insensitive seller name search"),
        has_bank_account=Boolean(description="Filter by presence of linked bank account"),
        description="Retrieve suppliers with optional banking status filtering"
    )

    # ====================
    # Product Information
    # ====================

    all_product_information = graphene.List(
        ProductInformationType,
        product_name=graphene.String(description="Partial case-insensitive product name search"),
        unit=graphene.String(description="Exact unit match"),
        quantity_min=Int(description="Minimum quantity threshold"),
        quantity_max=Int(description="Maximum quantity threshold"),
        description="Retrieve product specifications with range and search filtering"
    )

    # ====================
    # Purchase Orders
    # ====================

    purchase_order = graphene.Field(
        PurchaseOrderType,
        id=graphene.ID(required=True),
        description="Retrieve single PurchaseOrder by global Relay ID"
    )

    all_purchase_orders = graphene.List(
        PurchaseOrderType,
        status=graphene.String(description="Exact status match"),
        estimated_price_min=Int(description="Minimum estimated price"),
        estimated_price_max=Int(description="Maximum estimated price"),
        final_price_min=Int(description="Minimum final price"),
        final_price_max=Int(description="Maximum final price"),
        have_factor=Boolean(description="Filter by invoice/factor presence"),
        progress_min=graphene.Float(description="Minimum workflow progress percentage"),
        progress_max=graphene.Float(description="Maximum workflow progress percentage"),
        description="Advanced purchase order retrieval with financial and progress filtering"
    )

    # ====================
    # Invoices
    # ====================

    all_invoices = graphene.List(
        InvoiceType,
        invoice_number=graphene.String(description="Partial invoice number search"),
        title=graphene.String(description="Partial title search"),
        is_paid=Boolean(description="Exact payment status match"),
        seller_name=graphene.String(description="Partial search within seller name"),
        description="Retrieve invoices with payment and supplier filtering"
    )

    # ====================
    # Payments
    # ====================

    all_payments = graphene.List(
        PaymentType,
        payment_type=graphene.String(description="Exact payment type match"),
        amount_min=Int(description="Minimum payment amount"),
        amount_max=Int(description="Maximum payment amount"),
        invoice_id=graphene.String(description="Filter by linked invoice ID"),
        description="Retrieve payment records with amount range and invoice linkage"
    )

    # ====================
    # Single Object Resolvers
    # ====================

    def resolve_purchase_order(self, info, id):
        """Efficient single PurchaseOrder retrieval by global ID."""
        try:
            return PurchaseOrder.objects.get(pk=id)
        except PurchaseOrder.DoesNotExist:
            return None

    # ====================
    # List Query Resolvers
    # ====================

    def resolve_all_bank_accounts(self, info, owner_name=None, account_number=None):
        """Flexible bank account search with partial matching."""
        qs = BankAccount.objects.all()
        if owner_name:
            qs = qs.filter(owner_name__icontains=owner_name)
        if account_number:
            qs = qs.filter(account_number__icontains=account_number)
        return qs

    def resolve_all_sellers(self, info, name=None, has_bank_account=None):
        """Supplier search with optional banking status filter."""
        qs = Seller.objects.all()
        if name:
            qs = qs.filter(name__icontains=name)
        if has_bank_account is not None:
            qs = qs.filter(bank_account__exists=has_bank_account)
        return qs

    def resolve_all_product_information(self, info, product_name=None, unit=None, quantity_min=None, quantity_max=None):
        """Product catalog search with range filtering."""
        qs = ProductInformation.objects.all()
        if product_name:
            qs = qs.filter(product_name__icontains=product_name)
        if unit:
            qs = qs.filter(unit__iexact=unit)
        if quantity_min:
            qs = qs.filter(quantity__gte=quantity_min)
        if quantity_max:
            qs = qs.filter(quantity__lte=quantity_max)
        return qs

    def resolve_all_purchase_orders(
        self,
        info,
        status=None,
        estimated_price_min=None,
        estimated_price_max=None,
        final_price_min=None,
        final_price_max=None,
        have_factor=None,
        progress_min=None,
        progress_max=None,
    ):
        """Advanced purchase order retrieval with financial and workflow intelligence."""
        qs = PurchaseOrder.objects.all()

        if status:
            qs = qs.filter(status=status)
        if estimated_price_min:
            qs = qs.filter(estimated_price__gte=estimated_price_min)
        if estimated_price_max:
            qs = qs.filter(estimated_price__lte=estimated_price_max)
        if final_price_min:
            qs = qs.filter(final_price__gte=final_price_min)
        if final_price_max:
            qs = qs.filter(final_price__lte=final_price_max)
        if have_factor is not None:
            qs = qs.filter(have_factor=have_factor)

        # Progress-based filtering (computed field)
        if progress_min is not None or progress_max is not None:
            filtered = []
            for obj in qs:
                progress = PurchaseOrderType.resolve_progress_percentage(obj, info)
                if (progress_min is None or progress >= progress_min) and \
                   (progress_max is None or progress <= progress_max):
                    filtered.append(obj)
            return filtered

        return qs

    def resolve_all_invoices(self, info, invoice_number=None, title=None, is_paid=None, seller_name=None):
        """Invoice retrieval with payment status and supplier context."""
        qs = Invoice.objects.all()
        if invoice_number:
            qs = qs.filter(invoice_number__icontains=invoice_number)
        if title:
            qs = qs.filter(title__icontains=title)
        if is_paid is not None:
            qs = qs.filter(is_paid=is_paid)
        if seller_name:
            qs = qs.filter(seller__name__icontains=seller_name)
        return qs

    def resolve_all_payments(self, info, payment_type=None, amount_min=None, amount_max=None, invoice_id=None):
        """Payment record retrieval with financial range filtering."""
        qs = Payment.objects.all()
        if payment_type:
            qs = qs.filter(payment_type__iexact=payment_type)
        if amount_min:
            qs = qs.filter(amount__gte=amount_min)
        if amount_max:
            qs = qs.filter(amount__lte=amount_max)
        if invoice_id:
            qs = qs.filter(invoice=invoice_id)
        return qs