# apps/poultry_cutting/graphql/types.py
"""
Production-grade GraphQL ObjectTypes for the Poultry Cutting Production module.

This module provides enterprise-ready, Relay-compliant GraphQL types for
poultry cutting production series and related import/export/return records.
Designed for real-time production monitoring, yield analysis, quality control,
and return management in high-volume meat processing facilities.

Key features:
- Full Relay Node interface compliance
- Rich computed fields: total weights, yield percentage, return statistics
- Human-readable status, return type, and verification displays
- Aggregate metrics across related records
- Comprehensive filtering for operational insights
"""

import graphene
from graphene.relay import Node
from graphene_mongo import MongoengineObjectType
from graphene import Int, Float, String, Boolean

from apps.poultry_cutting_production.documents import (
    PoultryCuttingProductionSeries,
    PoultryCuttingImportProduct,
    PoultryCuttingExportProduct,
    PoultryCuttingReturnProduct, PRODUCTION_SERIES_STATUS_CHOICES, RETURN_TYPE_CHOICES,
)


class PoultryCuttingImportProductType(MongoengineObjectType):
    """
    GraphQL representation of imported raw material for cutting.
    """

    total_weight = Float(description="Calculated total weight: weight × number (rounded to 2 decimals)")

    class Meta:
        model = PoultryCuttingImportProduct
        interfaces = (Node,)
        description = "Incoming raw poultry for cutting with quantity, dispatch, and verification details."
        filter_fields = {
            "production_status": ["exact", "in"],
            "dispatch__status": ["exact"],
            "verified__status": ["exact"],
            "product__product": ["exact", "icontains"],
        }

    @staticmethod
    def resolve_total_weight(root, info) -> float:
        if root.product_information:
            w = root.product_information.weight or 0
            n = root.product_information.number or 0
            return round(w * n, 2)
        return 0.0


class PoultryCuttingExportProductType(MongoengineObjectType):
    """
    GraphQL representation of exported finished cut products.
    """

    total_weight = Float(description="Calculated total exported weight")

    class Meta:
        model = PoultryCuttingExportProduct
        interfaces = (Node,)
        description = "Finished cut products ready for delivery/sale."
        filter_fields = {
            "verified__status": ["exact"],
            "product__product": ["exact", "icontains"],
            "receiver_delivery_unit": ["exact", "icontains"],
        }

    @staticmethod
    def resolve_total_weight(root, info) -> float:
        if root.product_information:
            w = root.product_information.weight or 0
            n = root.product_information.number or 0
            return round(w * n, 2)
        return 0.0


class PoultryCuttingReturnProductType(MongoengineObjectType):
    """
    GraphQL representation of returned products.
    """

    total_weight = Float(description="Calculated total returned weight")
    return_type_display = String(description="Human-readable return type")

    class Meta:
        model = PoultryCuttingReturnProduct
        interfaces = (Node,)
        description = "Returned products from sales, production, or vehicles with usability assessment."
        filter_fields = {
            "return_type": ["exact", "in"],
            "is_useful": ["exact"],
            "is_repack": ["exact"],
            "verified__status": ["exact"],
            "product__product": ["exact", "icontains"],
        }

    @staticmethod
    def resolve_total_weight(root, info) -> float:
        if root.product_information:
            w = root.product_information.weight or 0
            n = root.product_information.number or 0
            return round(w * n, 2)
        return 0.0

    @staticmethod
    def resolve_return_type_display(root, info) -> str:
        display_map = dict(RETURN_TYPE_CHOICES)
        return display_map.get(root.return_type, root.return_type.replace("_", " ").title())


class PoultryCuttingProductionSeriesType(MongoengineObjectType):
    """
    Comprehensive GraphQL representation of a poultry cutting production series.

    Provides full production insights including yield calculation,
    return statistics, and workflow status.
    """

    # ====================
    # Aggregate Computed Fields
    # ====================

    total_import_weight = Float(description="Sum of total_weight from all import products")
    total_export_weight = Float(description="Sum of total_weight from all export products")
    total_return_weight = Float(description="Sum of total_weight from all return products")
    useful_return_weight = Float(description="Weight of useful returns")
    repack_return_weight = Float(description="Weight of returns marked for repacking")

    yield_percentage = Float(description="Production yield: (export / import) × 100 (rounded to 1 decimal)")

    import_count = Int(description="Number of import records")
    export_count = Int(description="Number of export records")
    return_count = Int(description="Number of return records")

    # ====================
    # Status & Display Fields
    # ====================

    status_display = String(description="Human-readable production status")
    is_active = Boolean(description="Whether production is ongoing")

    class Meta:
        model = PoultryCuttingProductionSeries
        interfaces = (Node,)
        description = (
            "Complete poultry cutting production batch with imports, exports, "
            "returns, multi-step verification, and performance metrics."
        )
        filter_fields = {
            "status": ["exact", "in"],
            "product_owner": ["exact", "icontains"],
            "create__date": ["exact", "gte", "lte"],
        }

    # ====================
    # Aggregate Resolvers
    # ====================

    @staticmethod
    def resolve_total_import_weight(root, info) -> float:
        imports = PoultryCuttingImportProduct.objects(poultry_cutting_production_series=root)
        total = sum(item.total_weight for item in imports if item.total_weight is not None)
        return round(total, 2)

    @staticmethod
    def resolve_total_export_weight(root, info) -> float:
        exports = PoultryCuttingExportProduct.objects(poultry_cutting_production_series=root)
        total = sum(item.total_weight for item in exports if item.total_weight is not None)
        return round(total, 2)

    @staticmethod
    def resolve_total_return_weight(root, info) -> float:
        returns = PoultryCuttingReturnProduct.objects(poultry_cutting_production_series=root)
        total = sum(item.total_weight for item in returns if item.total_weight is not None)
        return round(total, 2)

    @staticmethod
    def resolve_useful_return_weight(root, info) -> float:
        returns = PoultryCuttingReturnProduct.objects(
            poultry_cutting_production_series=root,
            is_useful=True
        )
        total = sum(item.total_weight for item in returns if item.total_weight is not None)
        return round(total, 2)

    @staticmethod
    def resolve_repack_return_weight(root, info) -> float:
        returns = PoultryCuttingReturnProduct.objects(
            poultry_cutting_production_series=root,
            is_repack=True
        )
        total = sum(item.total_weight for item in returns if item.total_weight is not None)
        return round(total, 2)

    @staticmethod
    def resolve_yield_percentage(root, info) -> float | None:
        import_weight = PoultryCuttingProductionSeriesType.resolve_total_import_weight(root, info)
        export_weight = PoultryCuttingProductionSeriesType.resolve_total_export_weight(root, info)
        if import_weight and import_weight > 0:
            return round((export_weight / import_weight) * 100, 1)
        return None

    @staticmethod
    def resolve_import_count(root, info) -> int:
        return PoultryCuttingImportProduct.objects(poultry_cutting_production_series=root).count()

    @staticmethod
    def resolve_export_count(root, info) -> int:
        return PoultryCuttingExportProduct.objects(poultry_cutting_production_series=root).count()

    @staticmethod
    def resolve_return_count(root, info) -> int:
        return PoultryCuttingReturnProduct.objects(poultry_cutting_production_series=root).count()

    # ====================
    # Status Resolvers
    # ====================

    @staticmethod
    def resolve_status_display(root, info) -> str:
        display_map = dict(PRODUCTION_SERIES_STATUS_CHOICES)
        return display_map.get(root.status, root.status.title())

    @staticmethod
    def resolve_is_active(root, info) -> bool:
        return root.status != "finished"

    # ====================
    # Node Resolution
    # ====================

    @staticmethod
    def get_node(cls, info, id):
        try:
            return PoultryCuttingProductionSeries.objects.get(pk=id)
        except PoultryCuttingProductionSeries.DoesNotExist:
            return None