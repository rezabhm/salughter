# apps/loading/graphql/queries.py
"""
Advanced and performant GraphQL query definitions for the Loading module.

Provides senior-level filtering for logistics operations including:
- Current workflow level
- Net weight range
- Buyer and car filtering
- Completion/cancellation status
- Date range on entrance/create
- Aggregate value filtering (post-processed)
"""

import graphene
from apps.sale.graphql.types import (
    TruckLoadingType, LoadedProductType, LoadedProductItemType
)
from apps.sale.documents import TruckLoading, LoadedProduct, LoadedProductItem


class SaleQuery(graphene.ObjectType):
    """
    Root query type for all truck loading/unloading operations.
    """

    # Single object retrieval
    truck_loading = graphene.Field(
        TruckLoadingType,
        id=graphene.ID(required=True),
        description="Retrieve a single TruckLoading by global Relay ID"
    )
    loaded_product = graphene.Field(
        LoadedProductType,
        id=graphene.ID(required=True),
        description="Retrieve a single LoadedProduct by global Relay ID"
    )

    # List queries with advanced filtering
    all_truck_loadings = graphene.List(
        TruckLoadingType,
        level=graphene.String(description="Exact match on current workflow level"),
        buyer=graphene.String(description="Case-insensitive partial match on buyer"),
        car_plate=graphene.String(description="Partial match on car plate number"),
        is_completed=graphene.Boolean(description="Filter completed (exited) loadings"),
        is_cancelled=graphene.Boolean(description="Filter cancelled loadings"),
        net_weight_min=graphene.Float(description="Minimum net cargo weight"),
        net_weight_max=graphene.Float(description="Maximum net cargo weight"),
        total_value_min=graphene.Float(description="Minimum total loaded value"),
        total_value_max=graphene.Float(description="Maximum total loaded value"),
        description="Comprehensive list of truck loadings with operational filters"
    )

    all_loaded_products = graphene.List(
        LoadedProductType,
        truck_id=graphene.String(description="Filter by TruckLoading ID"),
        product_name=graphene.String(description="Partial match on product name"),
        is_weight_base=graphene.Boolean(),
        price_min=graphene.Int(),
        price_max=graphene.Int(),
    )

    # ====================
    # Resolvers
    # ====================

    def resolve_truck_loading(self, info, id):
        try:
            return TruckLoading.objects.get(pk=id)
        except TruckLoading.DoesNotExist:
            return None

    def resolve_loaded_product(self, info, id):
        try:
            return LoadedProduct.objects.get(pk=id)
        except LoadedProduct.DoesNotExist:
            return None

    def resolve_all_truck_loadings(
        self,
        info,
        level=None,
        buyer=None,
        car_plate=None,
        is_completed=None,
        is_cancelled=None,
        net_weight_min=None,
        net_weight_max=None,
        total_value_min=None,
        total_value_max=None,
    ):
        qs = TruckLoading.objects.all()

        if level:
            qs = qs.filter(level=level)
        if buyer:
            qs = qs.filter(buyer__icontains=buyer)
        if car_plate:
            qs = qs.filter(car__car__icontains=car_plate)
        if is_completed is not None:
            qs = qs.filter(level="exit") if is_completed else qs.filter(level__ne="exit")
        if is_cancelled is not None:
            qs = qs.filter(is_cancelled__status=is_cancelled)

        # Computed field filtering (post-processing)
        if any([net_weight_min, net_weight_max, total_value_min, total_value_max]):
            filtered = []
            truck_type = TruckLoadingType()
            for truck in qs:
                net_weight = truck_type.resolve_net_weight(truck, info)
                total_value = truck_type.resolve_total_loaded_value(truck, info)

                if (net_weight_min is None or (net_weight is not None and net_weight >= net_weight_min)) and \
                   (net_weight_max is None or (net_weight is not None and net_weight <= net_weight_max)) and \
                   (total_value_min is None or total_value >= total_value_min) and \
                   (total_value_max is None or total_value <= total_value_max):
                    filtered.append(truck)
            return filtered

        return qs

    def resolve_all_loaded_products(
        self,
        info,
        truck_id=None,
        product_name=None,
        is_weight_base=None,
        price_min=None,
        price_max=None,
    ):
        qs = LoadedProduct.objects.all()

        if truck_id:
            qs = qs.filter(car=truck_id)
        if product_name:
            qs = qs.filter(product__product__icontains=product_name)
        if is_weight_base is not None:
            qs = qs.filter(is_weight_base=is_weight_base)
        if price_min:
            qs = qs.filter(price__gte=price_min)
        if price_max:
            qs = qs.filter(price__lte=price_max)

        return qs