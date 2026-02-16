# apps/production/graphql/queries.py
"""
Advanced GraphQL query definitions for Production module.

Provides senior-level filtering for slaughter operations including:
- Step/level progress
- Loss range and transit analysis
- Slaughter/order type
- Verification and planning status
- Performance metrics (average loss, net weight)
"""

import graphene

from apps.production.graphql.types import (
    ProductionSeriesType,
    ImportProductType,
    ImportProductFromWareHouseType,
    ExportProductType,
    ReturnProductType,
)
from apps.production.documents import (
    ProductionSeries,
    ImportProduct,
    ImportProductFromWareHouse,
    ExportProduct,
    ReturnProduct,
)


class ProductionQuery(graphene.ObjectType):
    """
    Root query type for all Production operations.
    """

    # Single retrieval
    production_series = graphene.Field(
        ProductionSeriesType,
        id=graphene.ID(required=True),
        description="Retrieve a single ProductionSeries by Relay global ID"
    )

    import_product = graphene.Field(
        ImportProductType,
        id=graphene.ID(required=True),
        description="Retrieve a single vehicle import record"
    )

    # List queries with advanced filtering
    all_production_series = graphene.List(
        ProductionSeriesType,
        status=graphene.String(),
        product_owner=graphene.Int(),
        average_loss_min=graphene.Float(description="Minimum average transit loss %"),
        average_loss_max=graphene.Float(description="Maximum average transit loss %"),
        has_high_loss=graphene.Boolean(description="Series with average loss > 5%"),
        description="List production series with performance and status filters"
    )

    all_import_products = graphene.List(
        ImportProductType,
        series_id=graphene.ID(),
        level_min=graphene.Int(),
        level_max=graphene.Int(),
        slaughter_type=graphene.String(),
        order_type=graphene.String(),
        planned=graphene.Boolean(),
        verified=graphene.Boolean(),
        cancelled=graphene.Boolean(),
        loss_percentage_min=graphene.Float(),
        loss_percentage_max=graphene.Float(),
        description="Vehicle imports with step progress and loss filtering"
    )

    all_warehouse_imports = graphene.List(
        ImportProductFromWareHouseType,
        series_id=graphene.ID(),
        verified=graphene.Boolean(),
        warehouse_unit=graphene.String(),
    )

    all_export_products = graphene.List(
        ExportProductType,
        series_id=graphene.ID(),
        receiver_unit=graphene.String(),
        verified=graphene.Boolean(),
    )

    all_return_products = graphene.List(
        ReturnProductType,
        series_id=graphene.ID(),
        return_type=graphene.String(),
        is_useful=graphene.Boolean(),
        is_repack=graphene.Boolean(),
    )

    # Resolvers
    @staticmethod
    def resolve_production_series(self, info, id):
        try:
            return ProductionSeries.objects.get(pk=id)
        except ProductionSeries.DoesNotExist:
            return None

    @staticmethod
    def resolve_import_product(self, info, id):
        try:
            return ImportProduct.objects.get(pk=id)
        except ImportProduct.DoesNotExist:
            return None

    @staticmethod
    def resolve_all_production_series(
        self,
        info,
        status=None,
        product_owner=None,
        average_loss_min=None,
        average_loss_max=None,
        has_high_loss=None,
    ):
        qs = ProductionSeries.objects.all()

        if status:
            qs = qs.filter(status=status)
        if product_owner is not None:
            qs = qs.filter(product_owner=product_owner)

        if any([average_loss_min, average_loss_max, has_high_loss]):
            filtered = []
            series_type = ProductionSeriesType()
            for series in qs:
                avg_loss = series_type.resolve_average_transit_loss_percentage(series, info)

                if (average_loss_min is None or (avg_loss is not None and avg_loss >= average_loss_min)) and \
                   (average_loss_max is None or (avg_loss is not None and avg_loss <= average_loss_max)) and \
                   (has_high_loss is None or (avg_loss is not None and avg_loss > 5 if has_high_loss else avg_loss <= 5)):
                    filtered.append(series)
            return filtered

        return qs.order_by("-create__date")

    @staticmethod
    def resolve_all_import_products(
        self,
        info,
        series_id=None,
        level_min=None,
        level_max=None,
        slaughter_type=None,
        order_type=None,
        planned=None,
        verified=None,
        cancelled=None,
        loss_percentage_min=None,
        loss_percentage_max=None,
    ):
        qs = ImportProduct.objects.all()

        if series_id:
            qs = qs.filter(production_series=series_id)
        if level_min is not None:
            qs = qs.filter(level__gte=level_min)
        if level_max is not None:
            qs = qs.filter(level__lte=level_max)
        if slaughter_type:
            qs = qs.filter(slaughter_type=slaughter_type)
        if order_type:
            qs = qs.filter(order_type=order_type)
        if planned is not None:
            qs = qs.filter(is_planned__status=planned)
        if verified is not None:
            qs = qs.filter(is_verified__status=verified)
        if cancelled is not None:
            qs = qs.filter(is_cancelled__status=cancelled)

        if loss_percentage_min or loss_percentage_max:
            filtered = []
            imp_type = ImportProductType()
            for imp in qs:
                loss_pct = imp_type.resolve_total_loss_percentage(imp, info)
                if (loss_percentage_min is None or (loss_pct is not None and loss_pct >= loss_percentage_min)) and \
                   (loss_percentage_max is None or (loss_pct is not None and loss_pct <= loss_percentage_max)):
                    filtered.append(imp)
            return filtered

        return qs

    @staticmethod
    def resolve_all_warehouse_imports(self, info, series_id=None, verified=None, warehouse_unit=None):
        qs = ImportProductFromWareHouse.objects.all()

        if series_id:
            qs = qs.filter(production_series=series_id)
        if verified is not None:
            qs = qs.filter(is_verified__status=verified)
        if warehouse_unit:
            qs = qs.filter(product_description__warehouse_unit__icontains=warehouse_unit)

        return qs

    @staticmethod
    def resolve_all_export_products(self, info, series_id=None, receiver_unit=None, verified=None):
        qs = ExportProduct.objects.all()

        if series_id:
            qs = qs.filter(production_series=series_id)
        if receiver_unit:
            qs = qs.filter(receiver_delivery_unit__icontains=receiver_unit)
        if verified is not None:
            qs = qs.filter(is_verified_by_receiver_delivery_unit_user__status=verified)

        return qs

    @staticmethod
    def resolve_all_return_products(self, info, series_id=None, return_type=None, is_useful=None, is_repack=None):
        qs = ReturnProduct.objects.all()

        if series_id:
            qs = qs.filter(production_series=series_id)
        if return_type:
            qs = qs.filter(return_type=return_type)
        if is_useful is not None:
            qs = qs.filter(is_useful=is_useful)
        if is_repack is not None:
            qs = qs.filter(is_repack=is_repack)

        return qs