# apps/orders/graphql/types.py
"""
Production-grade GraphQL ObjectTypes for the Orders module.

This module defines enterprise-ready, Relay-compliant GraphQL types for Order
and OrderItem models. Designed with operational dashboards, customer portals,
and reporting systems in mind, providing rich computed fields, workflow insights,
and human-readable metadata.

Key features:
- Full Relay Node interface compliance for global ID and caching
- Computed aggregate fields (total items, total weight) on Order
- Enhanced display fields for better client-side UX
- Comprehensive filtering support via Meta.filter_fields
- Defensive, null-safe resolvers with consistent formatting
"""

import graphene
from graphene.relay import Node
from graphene_mongo import MongoengineObjectType
from graphene import Int, Float, String, Boolean

from apps.order.documents import Order, OrderItem


class OrderItemType(MongoengineObjectType):
    """
    GraphQL's representation of an individual line item within a customer Order.

    Exposes product details, quantity, weight, and creation metadata.
    """

    # Computed display field
    total_weight = Float(
        description="Calculated total weight: quantity × weight per unit (rounded to 2 decimals)"
    )

    class Meta:
        model = OrderItem
        interfaces = (Node,)
        description = "A single product line item in a customer order with quantity and weight specifications."
        filter_fields = {
            "product": ["exact", "icontains", "istartswith"],
            "number": ["exact", "gte", "lte"],
            "weight": ["exact", "gte", "lte"],
            "order__id": ["exact"],
        }

    @staticmethod
    def resolve_total_weight(root: OrderItem, info) -> float:
        """
        Compute total weight for this item: number × weight.
        Handles zero/None cases gracefully.
        """
        if root.number is not None and root.weight is not None:
            return round(root.number * root.weight, 2)
        return 0.0


class OrderType(MongoengineObjectType):
    """
    Comprehensive GraphQL representation of a customer Order.

    Provides full visibility into order composition, workflow status,
    aggregate metrics, and audit information. Ideal for administrative
    dashboards and customer order tracking interfaces.

    Senior-level features:
    - Aggregate calculations (total items count, total weight)
    - Workflow state interpretation
    - Human-readable status and car display
    - Safe resolution with fallbacks
    """

    # ====================
    # Aggregate Computed Fields
    # ====================

    items_count = Int(
        description="Total number of distinct line items in this order"
    )
    total_items_quantity = Int(
        description="Sum of 'number' across all order items"
    )
    total_weight = Float(
        description="Sum of total_weight across all order items (rounded to 2 decimals)"
    )

    # ====================
    # Workflow & Status Fields
    # ====================

    is_verified = Boolean(
        description="Whether the order has been successfully verified"
    )
    is_cancelled = Boolean(
        description="Whether the order has been cancelled"
    )
    has_attachment = Boolean(
        description="Whether an attachment has been provided and confirmed"
    )
    status_display = String(
        description="Human-readable current workflow status of the order"
    )

    # ====================
    # Display Enhancements
    # ====================

    car_display = String(
        description="Formatted display of associated car (plate + driver) or 'Not Assigned'"
    )

    class Meta:
        model = Order
        interfaces = (Node,)
        description = (
            "A customer order containing buyer information, optional vehicle assignment, "
            "multiple product line items, and a multi-step workflow including attachment, "
            "verification, and cancellation states."
        )
        filter_fields = {
            "customer": ["exact", "icontains", "istartswith"],
            "car__id": ["exact"],
            "create__date": ["exact", "gte", "lte"],
        }

    # ====================
    # Aggregate Resolvers
    # ====================

    @staticmethod
    def resolve_items_count(root: Order, info) -> int:
        """Count of OrderItem documents linked to this order."""
        return OrderItem.objects.filter(order=root).count()

    @staticmethod
    def resolve_total_items_quantity(root: Order, info) -> int:
        """Sum of 'number' field across all items."""
        return OrderItem.objects.filter(order=root).sum("number") or 0

    @staticmethod
    def resolve_total_weight(root: Order, info) -> float:
        """Aggregate total weight from all items."""
        items = OrderItem.objects.filter(order=root)
        total = sum(item.number * item.weight for item in items if item.number and item.weight)
        return round(total, 2)

    # ====================
    # Workflow Resolvers
    # ====================

    @staticmethod
    def resolve_is_verified(root: Order, info) -> bool:
        return root.verified.status if root.verified else False

    @staticmethod
    def resolve_is_cancelled(root: Order, info) -> bool:
        return root.cancelled.status if root.cancelled else False

    @staticmethod
    def resolve_has_attachment(root: Order, info) -> bool:
        return root.attachment_status.status if root.attachment_status else False

    @staticmethod
    def resolve_status_display(root: Order, info) -> str:
        """Determine current human-readable status based on workflow flags."""
        if root.cancelled and root.cancelled.status:
            return "Cancelled"
        if root.verified and root.verified.status:
            return "Verified"
        if root.attachment_status and root.attachment_status.status:
            return "Attachment Confirmed"
        return "Pending Attachment"

    @staticmethod
    def resolve_car_display(root: Order, info) -> str:
        """Friendly display of assigned car."""
        if root.car:
            return f"{root.car.car or 'Unknown Plate'} - {root.car.driver or 'No Driver'}"
        return "Not Assigned"

    # ====================
    # Node Resolution
    # ====================

    @staticmethod
    def get_node(cls, info, id):
        try:
            return Order.objects.get(pk=id)
        except Order.DoesNotExist:
            return None