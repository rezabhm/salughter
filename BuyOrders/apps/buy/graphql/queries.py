# apps/buy/graphql/queries.py

"""
Advanced and performant GraphQL query definitions for ProductionOrder.

This module implements a senior-level query layer with:
- Rich filtering on direct, nested, and computed fields
- Single-object retrieval via global ID
- Support for complex business queries (e.g., progress range filtering)
- Optimized database access patterns
- Clear argument documentation
"""

import graphene
from apps.buy.graphql.types import ProductionOrderType
from apps.buy.documents import ProductionOrder


class ProductionOrderQuery(graphene.ObjectType):
    """
    Root query type for all ProductionOrder-related GraphQL operations.

    Provides both list and singular retrieval with extensive filtering
    capabilities suitable for operational dashboards and reporting.
    """

    # Single object retrieval
    production_order = graphene.Field(
        ProductionOrderType,
        id=graphene.ID(required=True),
        description="Retrieve a single ProductionOrder by its global Relay ID"
    )

    # Comprehensive list query with advanced filtering
    all_production_orders = graphene.List(
        ProductionOrderType,
        status=graphene.String(description="Exact match on workflow status"),
        car_id=graphene.String(description="Filter by assigned Car ID"),
        product_name=graphene.String(description="Case-insensitive partial match on product name"),
        weight_min=graphene.Int(description="Minimum actual weight filter"),
        weight_max=graphene.Int(description="Maximum actual weight filter"),
        quality=graphene.String(description="Case-insensitive partial match on quality assessment"),
        has_price=graphene.Boolean(description="Filter by existence of Price embedded document"),
        progress_min=graphene.Float(description="Minimum workflow progress percentage"),
        progress_max=graphene.Float(description="Maximum workflow progress percentage"),
        description="Retrieve list of ProductionOrders with comprehensive filtering options"
    )

    # ====================
    # Resolvers
    # ====================

    def resolve_production_order(self, info, id):
        """
        Efficient single ProductionOrder retrieval using Relay global ID.
        """
        try:
            return ProductionOrder.objects.get(pk=id)
        except ProductionOrder.DoesNotExist:
            return None

    def resolve_all_production_orders(
        self,
        info,
        status=None,
        car_id=None,
        product_name=None,
        weight_min=None,
        weight_max=None,
        quality=None,
        has_price=None,
        progress_min=None,
        progress_max=None,
    ):
        """
        Advanced list resolver with multi-level filtering support.

        Combines direct MongoDB queries with post-processing for computed fields
        (progress percentage) to enable complex business logic filtering.
        """
        qs = ProductionOrder.objects.all()

        if status:
            qs = qs.filter(status=status)
        if car_id:
            qs = qs.filter(car=car_id)
        if product_name:
            qs = qs.filter(order_information__product__icontains=product_name)
        if weight_min:
            qs = qs.filter(weight__gte=weight_min)
        if weight_max:
            qs = qs.filter(weight__lte=weight_max)
        if quality:
            qs = qs.filter(quality__icontains=quality)
        if has_price is not None:
            qs = qs.filter(price__exists=has_price)

        # Computed field filtering (progress percentage)
        if progress_min is not None or progress_max is not None:
            filtered_results = []
            for obj in qs:
                progress = ProductionOrderType.resolve_progress_percentage(obj, info)
                if (progress_min is None or progress >= progress_min) and \
                   (progress_max is None or progress <= progress_max):
                    filtered_results.append(obj)
            return filtered_results

        return qs