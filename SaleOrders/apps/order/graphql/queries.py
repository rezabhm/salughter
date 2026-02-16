# apps/orders/graphql/queries.py
"""
Advanced GraphQL query definitions for Order and OrderItem models.

Provides senior-level filtering capabilities including:
- Workflow state filtering
- Aggregate metric range filtering (total weight, items count)
- Nested field filtering (car, customer, product in items)
- Single object retrieval via Relay global ID
"""

import graphene
from apps.order.graphql.types import OrderType, OrderItemType
from apps.order.documents import Order, OrderItem


class OrdersQuery(graphene.ObjectType):
    """
    Root query type for all Order-related GraphQL operations.
    """

    # Single object retrievals
    order = graphene.Field(
        OrderType,
        id=graphene.ID(required=True),
        description="Retrieve a single Order by its global Relay ID"
    )

    order_item = graphene.Field(
        OrderItemType,
        id=graphene.ID(required=True),
        description="Retrieve a single OrderItem by its global Relay ID"
    )

    # List queries with advanced filtering
    all_orders = graphene.List(
        OrderType,
        customer=graphene.String(description="Case-insensitive partial match on customer name"),
        car_id=graphene.String(description="Filter by assigned Car ID"),
        status=graphene.String(description="Filter by workflow status: pending, attached, verified, cancelled"),
        total_weight_min=graphene.Float(description="Minimum total order weight"),
        total_weight_max=graphene.Float(description="Maximum total order weight"),
        items_count_min=graphene.Int(description="Minimum number of line items"),
        items_count_max=graphene.Int(description="Maximum number of line items"),
        description="Retrieve list of Orders with comprehensive business filters"
    )

    all_order_items = graphene.List(
        OrderItemType,
        order_id=graphene.String(description="Filter by parent Order ID"),
        product_name=graphene.String(description="Case-insensitive partial match on product name"),
        weight_min=graphene.Float(),
        weight_max=graphene.Float(),
        number_min=graphene.Int(),
        number_max=graphene.Int(),
        description="Retrieve OrderItems with flexible filtering"
    )

    # ====================
    # Resolvers
    # ====================

    def resolve_order(self, info, id):
        try:
            return Order.objects.get(pk=id)
        except Order.DoesNotExist:
            return None

    def resolve_order_item(self, info, id):
        try:
            return OrderItem.objects.get(pk=id)
        except OrderItem.DoesNotExist:
            return None

    def resolve_all_orders(
        self,
        info,
        customer=None,
        car_id=None,
        status=None,
        total_weight_min=None,
        total_weight_max=None,
        items_count_min=None,
        items_count_max=None,
    ):
        qs = Order.objects.all()

        if customer:
            qs = qs.filter(customer__icontains=customer)
        if car_id:
            qs = qs.filter(car=car_id)

        # Derived status filtering
        if status:
            if status == "cancelled":
                qs = qs.filter(cancelled__status=True)
            elif status == "verified":
                qs = qs.filter(verified__status=True)
            elif status == "attached":
                qs = qs.filter(attachment_status__status=True)
            elif status == "pending":
                qs = qs.filter(attachment_status__status__ne=True)

        # Computed aggregate filtering (post-processing)
        if any([total_weight_min, total_weight_max, items_count_min, items_count_max]):
            filtered = []
            for order in qs:
                order_type = OrderType()
                total_weight = order_type.resolve_total_weight(order, info)
                items_count = order_type.resolve_items_count(order, info)

                if (total_weight_min is None or total_weight >= total_weight_min) and \
                   (total_weight_max is None or total_weight <= total_weight_max) and \
                   (items_count_min is None or items_count >= items_count_min) and \
                   (items_count_max is None or items_count <= items_count_max):
                    filtered.append(order)
            return filtered

        return qs

    def resolve_all_order_items(
        self,
        info,
        order_id=None,
        product_name=None,
        weight_min=None,
        weight_max=None,
        number_min=None,
        number_max=None,
    ):
        qs = OrderItem.objects.all()

        if order_id:
            qs = qs.filter(order=order_id)
        if product_name:
            qs = qs.filter(product__icontains=product_name)
        if weight_min:
            qs = qs.filter(weight__gte=weight_min)
        if weight_max:
            qs = qs.filter(weight__lte=weight_max)
        if number_min:
            qs = qs.filter(number__gte=number_min)
        if number_max:
            qs = qs.filter(number__lte=number_max)

        return qs