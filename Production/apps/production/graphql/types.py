# apps/production/graphql/types.py
"""
Production-grade GraphQL ObjectTypes for the Production module.

This module provides enterprise-ready, Relay-compliant GraphQL types for
slaughterhouse production series and multi-step vehicle/warehouse imports,
exports, and returns. Designed for real-time monitoring of slaughter operations,
loss analysis, driver performance, and production efficiency.

Key features:
- Full Relay Node interface compliance
- Rich computed fields: net weight, total losses, transit loss percentage
- Current step display and progress estimation
- Aggregate metrics for imports/exports/returns
- Human-readable displays for types and statuses
"""

import graphene
from graphene.relay import Node
from graphene_mongo import MongoengineObjectType
from graphene import Int, Float, String, Boolean

from apps.production.documents import (
    ProductionSeries,
    ImportProduct,
    ImportProductFromWareHouse,
    ExportProduct,
    ReturnProduct,
    FirstStepImportCar, SecondStepImportCar, ThirdStepImportCar,
    FourthStepImportCar, FifthStepImportCar, SixthStepImportCar, SeventhStepImportCar, PRODUCTION_SERIES_STATUS_CHOICES,
    RETURN_TYPE_CHOICES,
)


# Embedded step types (minimal - only needed fields)
class FirstStepImportCarType(MongoengineObjectType):
    class Meta:
        model = FirstStepImportCar
        only_fields = ("entrance_to_slaughter",)


class SecondStepImportCarType(MongoengineObjectType):
    gross_weight = Float()
    tare_weight = Float()

    class Meta:
        model = SecondStepImportCar
        only_fields = ("full_weight", "source_weight", "cage_number", "product_number_per_cage")


class FifthStepImportCarType(MongoengineObjectType):
    net_weight = Float(description="Calculated net weight after losses")

    class Meta:
        model = FifthStepImportCar
        only_fields = (
            "empty_weight", "transit_losses_weight", "transit_losses_number",
            "losses_weight", "losses_number", "fuel", "extra_description"
        )

    @staticmethod
    def resolve_net_weight(root, info) -> float:
        if root.empty_weight is not None:
            gross = root.source_weight or 0  # from second step if linked
            return round(gross - root.empty_weight - (root.transit_losses_weight or 0) - (root.losses_weight or 0), 2)
        return 0.0


class ImportProductType(MongoengineObjectType):
    """
    GraphQL representation of vehicle-based import with 7-step process.
    """

    current_step = Int(description="Current progress level (1-7)")
    current_step_display = String(description="Human-readable current step name")

    net_weight = Float(description="Calculated net cargo weight after all losses")
    total_transit_loss_weight = Float(description="Total weight lost in transit")
    total_loss_percentage = Float(description="Overall loss percentage from gross to net")

    class Meta:
        model = ImportProduct
        interfaces = (Node,)
        description = "Live bird import via vehicle with detailed 7-step weighing and loss tracking."
        filter_fields = {
            "level": ["exact", "gte", "lte"],
            "slaughter_type": ["exact", "in"],
            "order_type": ["exact", "in"],
            "is_planned__status": ["exact"],
            "is_verified__status": ["exact"],
            "is_cancelled__status": ["exact"],
            "car__car": ["exact", "icontains"],
            "agriculture__agriculture": ["exact", "icontains"],
        }

    @staticmethod
    def resolve_current_step(root, info) -> int:
        return root.level

    @staticmethod
    def resolve_current_step_display(root, info) -> str:
        step_map = {
            1: "Entrance Recorded",
            2: "Gross Weighing & Cage Count",
            3: "Production Started",
            4: "Production Finished",
            5: "Empty Weighing & Losses",
            6: "Exit Recorded",
            7: "Final Verification",
        }
        return step_map.get(root.level, f"Step {root.level}")

    @staticmethod
    def resolve_net_weight(root, info) -> float | None:
        if root.fifth_step and root.second_step:
            gross = root.second_step.full_weight or 0
            empty = root.fifth_step.empty_weight or 0
            transit = root.fifth_step.transit_losses_weight or 0
            losses = root.fifth_step.losses_weight or 0
            return round(gross - empty - transit - losses, 2)
        return None

    @staticmethod
    def resolve_total_transit_loss_weight(root, info) -> float:
        if root.fifth_step:
            transit = root.fifth_step.transit_losses_weight or 0
            losses = root.fifth_step.losses_weight or 0
            return round(transit + losses, 2)
        return 0.0

    @staticmethod
    def resolve_total_loss_percentage(root, info) -> float | None:
        if root.second_step and root.second_step.full_weight and root.second_step.full_weight > 0:
            gross = root.second_step.full_weight
            net = ImportProductType.resolve_net_weight(root, info) or 0
            loss = gross - net
            return round((loss / gross) * 100, 2)
        return None


class ImportProductFromWareHouseType(MongoengineObjectType):
    """
    GraphQL representation of warehouse import.
    """

    class Meta:
        model = ImportProductFromWareHouse
        interfaces = (Node,)
        description = "Internal warehouse transfer to production line."
        filter_fields = {
            "level": ["exact"],
            "is_verified__status": ["exact"],
            "product_description__warehouse_unit": ["exact", "icontains"],
        }


class ExportProductType(MongoengineObjectType):
    """
    GraphQL representation of exported finished products.
    """

    total_weight = Float(description="Product information total weight")

    class Meta:
        model = ExportProduct
        interfaces = (Node,)
        description = "Finished goods exported from production."
        filter_fields = {
            "receiver_delivery_unit": ["exact", "icontains"],
            "is_verified_by_receiver_delivery_unit_user__status": ["exact"],
        }

    @staticmethod
    def resolve_total_weight(root, info) -> float:
        if root.product_information:
            return round((root.product_information.weight or 0) * (root.product_information.number or 0), 2)
        return 0.0


class ReturnProductType(MongoengineObjectType):
    """
    GraphQL representation of returned products.
    """

    total_weight = Float(description="Returned product total weight")
    return_type_display = String(description="Human-readable return type")

    class Meta:
        model = ReturnProduct
        interfaces = (Node,)
        description = "Returns to production with usability assessment."
        filter_fields = {
            "return_type": ["exact", "in"],
            "is_useful": ["exact"],
            "is_repack": ["exact"],
            "verified__status": ["exact"],
        }

    @staticmethod
    def resolve_total_weight(root, info) -> float:
        if root.product_information:
            return round((root.product_information.weight or 0) * (root.product_information.number or 0), 2)
        return 0.0

    @staticmethod
    def resolve_return_type_display(root, info) -> str:
        display_map = dict(RETURN_TYPE_CHOICES)
        return display_map.get(root.return_type, root.return_type.replace("_", " ").title())


class ProductionSeriesType(MongoengineObjectType):
    """
    Comprehensive GraphQL representation of a production series.

    Provides full operational insights including average losses,
    total throughput, and workflow status.
    """

    # Aggregate metrics
    import_count = Int(description="Number of vehicle imports")
    warehouse_import_count = Int(description="Number of warehouse imports")
    export_count = Int(description="Number of exports")
    return_count = Int(description="Number of returns")

    average_transit_loss_percentage = Float(description="Average loss % across vehicle imports")
    total_net_weight = Float(description="Sum of net weights from vehicle imports")

    status_display = String(description="Human-readable series status")

    class Meta:
        model = ProductionSeries
        interfaces = (Node,)
        description = "Complete production batch with multi-source imports, exports, and returns."
        filter_fields = {
            "status": ["exact", "in"],
            "product_owner": ["exact"],
            "create__date": ["exact", "gte", "lte"],
        }

    @staticmethod
    def resolve_import_count(root, info) -> int:
        return ImportProduct.objects(production_series=root).count()

    @staticmethod
    def resolve_warehouse_import_count(root, info) -> int:
        return ImportProductFromWareHouse.objects(production_series=root).count()

    @staticmethod
    def resolve_export_count(root, info) -> int:
        return ExportProduct.objects(production_series=root).count()

    @staticmethod
    def resolve_return_count(root, info) -> int:
        return ReturnProduct.objects(production_series=root).count()

    @staticmethod
    def resolve_average_transit_loss_percentage(root, info) -> float | None:
        imports = ImportProduct.objects(production_series=root)
        losses = [imp.total_loss_percentage for imp in imports if imp.total_loss_percentage is not None]
        if losses:
            return round(sum(losses) / len(losses), 2)
        return None

    @staticmethod
    def resolve_total_net_weight(root, info) -> float:
        imports = ImportProduct.objects(production_series=root)
        total = sum(imp.net_weight or 0 for imp in imports)
        return round(total, 2)

    @staticmethod
    def resolve_status_display(root, info) -> str:
        display_map = dict(PRODUCTION_SERIES_STATUS_CHOICES)
        return display_map.get(root.status, root.status.title())