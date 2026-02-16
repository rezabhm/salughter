# apps/loading/graphql/types.py
"""
Production-grade GraphQL ObjectTypes for the Loading module.

This module provides enterprise-ready, Relay-compliant GraphQL types for the truck
loading/unloading workflow, including TruckLoading, LoadedProduct, and detailed
item breakdowns. Designed for real-time logistics dashboards, weighing stations,
and financial reporting systems.

Key features:
- Full Relay Node interface compliance
- Rich computed fields: net weight, total quantity, total value, workflow progress
- Human-readable status and level displays
- Aggregate calculations across nested LoadedProduct and items
- Comprehensive filtering support for operational queries
- Defensive resolvers with precise rounding and null-safety
"""

import graphene
from graphene.relay import Node
from graphene_mongo import MongoengineObjectType
from graphene import Int, Float, String, Boolean

from apps.sale.documents import (
    TruckLoading, CarWeight, LoadedProduct, LoadedProductItem
)
from apps.core.documents import Car, Product


class CarWeightType(MongoengineObjectType):
    """
    Embedded GraphQL type for a single truck weighing event.
    """

    class Meta:
        model = CarWeight
        description = "Records a single weighing event with weight and timestamp."
        only_fields = ("id", "weight", "date")


class LoadedProductItemType(MongoengineObjectType):
    """
    GraphQL representation of a quantity breakdown for a loaded product.
    """

    total_weight = Float(
        description="Total weight: number × weight per unit (rounded to 2 decimals)"
    )

    class Meta:
        model = LoadedProductItem
        interfaces = (Node,)
        description = "Detailed batch/item entry for a loaded product with weight and count."
        filter_fields = {
            "weight": ["exact", "gte", "lte"],
            "number": ["exact", "gte", "lte"],
            "loaded_product__id": ["exact"],
        }

    @staticmethod
    def resolve_total_weight(root: LoadedProductItem, info) -> float:
        if root.weight is not None and root.number is not None:
            return round(root.weight * root.number, 2)
        return 0.0


class LoadedProductType(MongoengineObjectType):
    """
    GraphQL type for a product being loaded onto a truck.
    Includes pricing, base type (weight/count), and aggregate metrics.
    """

    # Computed fields
    items_count = Int(description="Number of LoadedProductItem entries")
    total_quantity = Int(description="Sum of 'number' across all items")
    total_weight = Float(description="Sum of total_weight across all items (rounded to 2 decimals)")
    total_value = Float(description="Total monetary value: price × total_quantity or total_weight (rounded to 2 decimals)")
    pricing_basis_display = String(description="Human-readable pricing basis: 'Weight-based' or 'Count-based'")

    class Meta:
        model = LoadedProduct
        interfaces = (Node,)
        description = (
            "A product loaded onto a truck with pricing, creation audit, "
            "and multiple quantity/weight breakdowns."
        )
        filter_fields = {
            "price": ["exact", "gte", "lte"],
            "is_weight_base": ["exact"],
            "product__product": ["exact", "icontains"],
            "car__id": ["exact"],
        }

    @staticmethod
    def resolve_items_count(root: LoadedProduct, info) -> int:
        return LoadedProductItem.objects.filter(loaded_product=root).count()

    @staticmethod
    def resolve_total_quantity(root: LoadedProduct, info) -> int:
        return LoadedProductItem.objects.filter(loaded_product=root).sum("number") or 0

    @staticmethod
    def resolve_total_weight(root: LoadedProduct, info) -> float:
        items = LoadedProductItem.objects.filter(loaded_product=root)
        total = sum(item.weight * item.number for item in items if item.weight and item.number)
        return round(total, 2)

    @staticmethod
    def resolve_total_value(root: LoadedProduct, info) -> float:
        basis_value = (
            LoadedProductType.resolve_total_weight(root, info)
            if root.is_weight_base
            else LoadedProductType.resolve_total_quantity(root, info)
        )
        if root.price is not None:
            return round(root.price * basis_value, 2)
        return 0.0

    @staticmethod
    def resolve_pricing_basis_display(root: LoadedProduct, info) -> str:
        return "Weight-based" if root.is_weight_base else "Count-based"


class TruckLoadingType(MongoengineObjectType):
    """
    Comprehensive GraphQL representation of the truck loading/unloading lifecycle.

    Provides full operational visibility including:
    - Workflow progress and current level
    - Net cargo weight calculation
    - Total loaded value
    - Human-readable status and timing
    - Cancellation state
    """

    # ====================
    # Weight & Cargo Computed Fields
    # ====================

    net_weight = Float(
        description="Net cargo weight: last_weight - first_weight (rounded to 2 decimals). None if incomplete."
    )
    total_loaded_value = Float(
        description="Sum of total_value across all LoadedProduct entries (rounded to 2 decimals)"
    )

    # ====================
    # Workflow & Progress Fields
    # ====================

    progress_percentage = Float(
        description="Workflow completion percentage (0.0–100.0) based on current level"
    )
    level_display = String(
        description="Human-readable current process level"
    )
    is_completed = Boolean(description="Whether the truck has exited successfully")
    is_cancelled = Boolean(description="Whether the loading process was cancelled")

    # ====================
    # Display Enhancements
    # ====================

    car_display = String(description="Formatted car plate and driver")
    buyer_display = String(description="Buyer name or 'Not Specified' if empty")

    class Meta:
        model = TruckLoading
        interfaces = (Node,)
        description = (
            "Complete truck loading/unloading process tracking entrance, weighings, "
            "product loading, exit, and cancellation with full financial and operational insights."
        )
        filter_fields = {
            "level": ["exact", "in"],
            "buyer": ["exact", "icontains"],
            "car__car": ["exact", "icontains"],
            "create_at__date": ["exact", "gte", "lte"],
            "entrance_date__date": ["exact", "gte", "lte"],
        }

    # ====================
    # Weight Resolvers
    # ====================

    @staticmethod
    def resolve_net_weight(root: TruckLoading, info) -> float | None:
        if root.first_weight and root.first_weight.weight is not None and \
           root.last_weight and root.last_weight.weight is not None:
            return round(root.last_weight.weight - root.first_weight.weight, 2)
        return None

    @staticmethod
    def resolve_total_loaded_value(root: TruckLoading, info) -> float:
        products = LoadedProduct.objects.filter(car=root)
        total = sum(prod.total_value for prod in products if prod.total_value is not None)
        return round(total, 2)

    # ====================
    # Workflow Resolvers
    # ====================

    @staticmethod
    def resolve_progress_percentage(root: TruckLoading, info) -> float:
        level_flow = ["entrance", "first_weighting", "last_weighting", "exit"]
        if root.is_cancelled and root.is_cancelled.status:
            return 0.0
        if root.level == "exit":
            return 100.0
        if root.level == "cancel":
            return 0.0

        try:
            current_idx = level_flow.index(root.level)
            return round((current_idx + 1) / len(level_flow) * 100, 1)
        except ValueError:
            return 0.0

    @staticmethod
    def resolve_level_display(root: TruckLoading, info) -> str:
        display_map = {
            "entrance": "Entered Facility",
            "first_weighting": "First Weighing Done",
            "last_weighting": "Loading Complete – Final Weighing",
            "exit": "Exited Facility",
            "cancel": "Cancelled",
        }
        return display_map.get(root.level, root.level.title())

    @staticmethod
    def resolve_is_completed(root: TruckLoading, info) -> bool:
        return root.level == "exit"

    @staticmethod
    def resolve_is_cancelled(root: TruckLoading, info) -> bool:
        return root.is_cancelled.status if root.is_cancelled else False

    # ====================
    # Display Resolvers
    # ====================

    @staticmethod
    def resolve_car_display(root: TruckLoading, info) -> str:
        if root.car:
            plate = root.car.car or "Unknown Plate"
            driver = root.car.driver or "No Driver"
            return f"{plate} - {driver}"
        return "Not Assigned"

    @staticmethod
    def resolve_buyer_display(root: TruckLoading, info) -> str:
        return root.buyer or "Not Specified"

    # ====================
    # Node Resolution
    # ====================

    @staticmethod
    def get_node(cls, info, id):
        try:
            return TruckLoading.objects.get(pk=id)
        except TruckLoading.DoesNotExist:
            return None