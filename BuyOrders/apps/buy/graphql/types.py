# apps/buy/graphql/types.py

"""
Production-grade GraphQL ObjectTypes for the Buy module.

This module defines highly advanced, performant, and feature-rich GraphQL types
specifically tailored for the ProductionOrder domain model. Every type adheres
to Relay specification standards while providing extensive computed fields,
human-readable metadata, financial calculations, and workflow insights.

Key features:
- Full compliance with Relay Node interface for global ID support and caching
- Rich set of resolver-optimized computed fields for cost analysis and progress tracking
- Comprehensive field-level documentation for superior developer experience in GraphiQL/Apollo Studio
- Professional resolver implementations with null-safety and rounding precision
- Advanced filtering capabilities via Meta.filter_fields for efficient querying
- Human-centric display fields to enhance client-side UX without additional processing
"""

import graphene
from graphene.relay import Node
from graphene_mongo import MongoengineObjectType
from graphene import Float, String, Boolean

from apps.buy.documents import ProductionOrder
from apps.core.documents import Car, OrderProductInformation, Price


class ProductionOrderType(MongoengineObjectType):
    """
    Comprehensive and enterprise-level GraphQL representation of ProductionOrder.

    This type exposes the entire production/buying lifecycle with deep business
    intelligence through carefully crafted computed fields. It is designed for
    high-performance applications requiring real-time financial insights,
    workflow monitoring, and detailed operational analytics.

    The implementation follows senior-level best practices including:
    - Precise floating-point calculations with consistent rounding
    - Defensive null handling in all resolvers
    - Clear separation of concerns between data fetching and computation
    - Optimized node resolution for single-object lookups
    """

    # ====================
    # Financial Computed Fields
    # ====================

    total_purchase_cost = Float(
        description="Calculated purchase cost based on unit price × actual received weight (rounded to 2 decimal places)"
    )
    transportation_cost = Float(
        description="Direct transportation expense extracted from the embedded Price document"
    )
    internal_cost = Float(
        description="Additional internal overhead costs from the embedded Price document"
    )
    total_cost = Float(
        description="Grand total cost combining purchase, transportation, and internal expenses (rounded to 2 decimals)"
    )

    # ====================
    # Workflow & Progress Fields
    # ====================

    progress_percentage = Float(
        description="Precise workflow completion percentage (0.0–100.0) derived from current status position in the defined flow"
    )
    is_completed = Boolean(
        description="Boolean indicator denoting whether the order has reached final 'done' status"
    )
    is_cancelled = Boolean(
        description="Boolean indicator denoting whether the order has been cancelled at any stage"
    )
    status_display = String(
        description="Localized, human-readable translation of the technical status value"
    )

    # ====================
    # Quality & Delivery Summary
    # ====================

    quality_display = String(
        description="Formatted quality assessment with fallback to 'Not Assessed' when no value is provided"
    )

    class Meta:
        """
        Meta configuration for the ProductionOrder GraphQL type.

        - Inherits all fields from the underlying Mongoengine ProductionOrder model
        - Implements Relay Node interface for global object identification
        - Provides detailed type description for API documentation tools
        - Defines advanced filtering capabilities for efficient data retrieval
        """
        model = ProductionOrder
        interfaces = (Node,)
        description = (
            "A complete production/buying order encapsulating vehicle assignment, "
            "product origin details, required vs actual quantities, multi-step verification workflow, "
            "quality evaluation, and comprehensive pricing structure with cost breakdowns."
        )
        filter_fields = {
            "status": ["exact", "in", "icontains"],
            "weight": ["exact", "gte", "lte", "range"],
            "quality": ["exact", "icontains", "regex"],
            "car__car": ["exact", "icontains"],
            "order_information__product": ["exact", "icontains"],
            "order_information__agriculture": ["exact", "icontains"],
        }

    # ====================
    # Financial Resolvers
    # ====================

    @staticmethod
    def resolve_total_purchase_cost(root: ProductionOrder, info) -> float | None:
        """
        Calculate total purchase cost using unit price and actual weight.

        Returns None if required data is missing to prevent misleading calculations.
        """
        if root.price and root.price.purchase_price_per_unit is not None and root.weight is not None:
            return round(root.price.purchase_price_per_unit * root.weight, 2)
        return None

    @staticmethod
    def resolve_transportation_cost(root: ProductionOrder, info) -> float:
        """Extract and return transportation cost with safe default of 0.0."""
        return float(root.price.transportation_price) if root.price and root.price.transportation_price is not None else 0.0

    @staticmethod
    def resolve_internal_cost(root: ProductionOrder, info) -> float:
        """Extract and return internal overhead cost with safe default of 0.0."""
        return float(root.price.cost_price) if root.price and root.price.cost_price is not None else 0.0

    @staticmethod
    def resolve_total_cost(root: ProductionOrder, info) -> float:
        """
        Compute grand total cost by aggregating all cost components.

        Handles null values gracefully and applies consistent rounding.
        """
        purchase = ProductionOrderType.resolve_total_purchase_cost(root, info) or 0.0
        transport = ProductionOrderType.resolve_transportation_cost(root, info)
        internal = ProductionOrderType.resolve_internal_cost(root, info)
        return round(purchase + transport + internal, 2)

    # ====================
    # Workflow Resolvers
    # ====================

    @staticmethod
    def resolve_progress_percentage(root: ProductionOrder, info) -> float:
        """
        Calculate workflow progress percentage based on predefined status flow.

        - Failed or cancelled states return 0.0%
        - Completed ('done') returns 100.0%
        - Intermediate states return proportional percentage with one decimal precision
        """
        status_flow = [
            "pending for verified",
            "pending for received",
            "pending for finished",
            "done",
        ]
        terminal_failed_states = {"unverified", "unreceived", "unfinished", "cancelled"}

        if root.status in terminal_failed_states:
            return 0.0
        if root.status == "done":
            return 100.0

        try:
            current_index = status_flow.index(root.status)
            return round((current_index + 1) / len(status_flow) * 100, 1)
        except ValueError:
            return 0.0

    @staticmethod
    def resolve_is_completed(root: ProductionOrder, info) -> bool:
        """Simple boolean check for final completion status."""
        return root.status == "done"

    @staticmethod
    def resolve_is_cancelled(root: ProductionOrder, info) -> bool:
        """Simple boolean check for cancelled status."""
        return root.status == "cancelled"

    @staticmethod
    def resolve_status_display(root: ProductionOrder, info) -> str:
        """
        Provide localized, user-friendly status label.

        Uses explicit mapping for known states with fallback to capitalized formatting.
        """
        display_map = {
            "pending for verified": "Pending Verification",
            "pending for received": "Awaiting Delivery",
            "pending for finished": "Processing in Progress",
            "done": "Completed",
            "cancelled": "Cancelled",
            "unverified": "Verification Rejected",
            "unreceived": "Delivery Failed",
            "unfinished": "Processing Incomplete",
        }
        return display_map.get(root.status, root.status.replace("_", " ").title())

    @staticmethod
    def resolve_quality_display(root: ProductionOrder, info) -> str:
        """Return quality assessment with graceful fallback when not provided."""
        return root.quality or "Not Assessed"

    # ====================
    # Node Resolution
    # ====================

    @staticmethod
    def get_node(cls, info, id):
        """
        Efficient single-object retrieval optimized for Relay global ID resolution.

        Uses direct primary key lookup for maximum performance.
        """
        try:
            return ProductionOrder.objects.get(pk=id)
        except ProductionOrder.DoesNotExist:
            return None