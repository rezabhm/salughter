# apps/poultry_cutting/graphql/queries.py
"""
Advanced GraphQL query definitions for Poultry Cutting Production.

Provides senior-level filtering for production monitoring including:
- Status, date range, yield range
- Return type and usability
- Verification status across imports/exports/returns
- Performance and quality metrics
"""

import graphene

from apps.poultry_cutting_production.graphql.types import (
    PoultryCuttingProductionSeriesType,
    PoultryCuttingImportProductType,
    PoultryCuttingExportProductType,
    PoultryCuttingReturnProductType,
)
from apps.poultry_cutting_production.documents import (
    PoultryCuttingProductionSeries,
    PoultryCuttingImportProduct,
    PoultryCuttingExportProduct,
    PoultryCuttingReturnProduct,
)


class PoultryCuttingQuery(graphene.ObjectType):
    """
    Root query type for all Poultry Cutting Production operations.
    """

    # Single retrieval
    poultry_cutting_series = graphene.Field(
        PoultryCuttingProductionSeriesType,
        id=graphene.ID(required=True),
        description="Retrieve a single production series by Relay global ID"
    )

    # List queries with advanced filtering
    all_poultry_cutting_series = graphene.List(
        PoultryCuttingProductionSeriesType,
        status=graphene.String(description="Filter by production status (pending/started/finished)"),
        product_owner=graphene.String(description="Case-insensitive partial match on owner"),
        yield_min=graphene.Float(description="Minimum yield percentage"),
        yield_max=graphene.Float(description="Maximum yield percentage"),
        has_returns=graphene.Boolean(description="Series with any returns"),
        description="Comprehensive list of poultry cutting production series with performance filters"
    )

    all_import_products = graphene.List(
        PoultryCuttingImportProductType,
        series_id=graphene.ID(description="Filter by parent production series"),
        production_status=graphene.String(),
        dispatched=graphene.Boolean(description="Filter by dispatch status"),
        verified=graphene.Boolean(description="Filter by verification status"),
    )

    all_export_products = graphene.List(
        PoultryCuttingExportProductType,
        series_id=graphene.ID(),
        verified=graphene.Boolean(),
        receiver_unit=graphene.String(),
    )

    all_return_products = graphene.List(
        PoultryCuttingReturnProductType,
        series_id=graphene.ID(),
        return_type=graphene.String(),
        is_useful=graphene.Boolean(),
        is_repack=graphene.Boolean(),
        verified=graphene.Boolean(),
    )

    # Resolvers
    def resolve_poultry_cutting_series(self, info, id):
        try:
            return PoultryCuttingProductionSeries.objects.get(pk=id)
        except PoultryCuttingProductionSeries.DoesNotExist:
            return None

    def resolve_all_poultry_cutting_series(
        self,
        info,
        status=None,
        product_owner=None,
        yield_min=None,
        yield_max=None,
        has_returns=None,
    ):
        qs = PoultryCuttingProductionSeries.objects.all()

        if status:
            qs = qs.filter(status=status)
        if product_owner:
            qs = qs.filter(product_owner__icontains=product_owner)

        # Computed filtering
        if any([yield_min, yield_max, has_returns]):
            filtered = []
            series_type = PoultryCuttingProductionSeriesType()
            for series in qs:
                yield_pct = series_type.resolve_yield_percentage(series, info)
                return_cnt = series_type.resolve_return_count(series, info)

                if (yield_min is None or (yield_pct is not None and yield_pct >= yield_min)) and \
                   (yield_max is None or (yield_pct is not None and yield_pct <= yield_max)) and \
                   (has_returns is None or (return_cnt > 0 if has_returns else return_cnt == 0)):
                    filtered.append(series)
            return filtered

        return qs.order_by("-create__date")

    def resolve_all_import_products(
        self,
        info,
        series_id=None,
        production_status=None,
        dispatched=None,
        verified=None,
    ):
        qs = PoultryCuttingImportProduct.objects.all()

        if series_id:
            qs = qs.filter(poultry_cutting_production_series=series_id)
        if production_status:
            qs = qs.filter(production_status=production_status)
        if dispatched is not None:
            qs = qs.filter(dispatch__status=dispatched)
        if verified is not None:
            qs = qs.filter(verified__status=verified)

        return qs

    def resolve_all_export_products(
        self,
        info,
        series_id=None,
        verified=None,
        receiver_unit=None,
    ):
        qs = PoultryCuttingExportProduct.objects.all()

        if series_id:
            qs = qs.filter(poultry_cutting_production_series=series_id)
        if verified is not None:
            qs = qs.filter(verified__status=verified)
        if receiver_unit:
            qs = qs.filter(receiver_delivery_unit__icontains=receiver_unit)

        return qs

    def resolve_all_return_products(
        self,
        info,
        series_id=None,
        return_type=None,
        is_useful=None,
        is_repack=None,
        verified=None,
    ):
        qs = PoultryCuttingReturnProduct.objects.all()

        if series_id:
            qs = qs.filter(poultry_cutting_production_series=series_id)
        if return_type:
            qs = qs.filter(return_type=return_type)
        if is_useful is not None:
            qs = qs.filter(is_useful=is_useful)
        if is_repack is not None:
            qs = qs.filter(is_repack=is_repack)
        if verified is not None:
            qs = qs.filter(verified__status=verified)

        return qs