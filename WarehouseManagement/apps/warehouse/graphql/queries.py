# apps/warehouse/graphql/queries.py
"""
Advanced GraphQL query definitions for Warehouse & Inventory management.

Provides senior-level filtering for stock control including:
- Expiry range and low stock alerts
- Perishable/non-perishable
- Warehouse status and type
- Product and quantity range
- Transaction direction and verification
"""

import graphene

from apps.warehouse.graphql.types import (
    WarehouseType, InventoryType, TransactionType
)
from apps.warehouse.documents import Warehouse, Inventory, Transaction


class WarehouseQuery(graphene.ObjectType):
    """
    Root query type for all Warehouse & Inventory operations.
    """

    # Single retrieval
    warehouse = graphene.Field(
        WarehouseType,
        id=graphene.ID(required=True),
        description="Retrieve a single warehouse by Relay global ID"
    )

    inventory_item = graphene.Field(
        InventoryType,
        id=graphene.ID(required=True),
        description="Retrieve a specific inventory record"
    )

    # Comprehensive list queries
    all_warehouses = graphene.List(
        WarehouseType,
        is_active=graphene.Boolean(),
        is_production=graphene.Boolean(),
        name_contains=graphene.String(),
        description="List warehouses with status and type filtering"
    )

    all_inventory = graphene.List(
        InventoryType,
        warehouse_id=graphene.ID(),
        product_name=graphene.String(description="Partial match on product name"),
        perishable_only=graphene.Boolean(),
        expired=graphene.Boolean(description="Only expired items"),
        expiring_soon=graphene.Boolean(description="Expiring within 7 days"),
        low_stock=graphene.Boolean(),
        min_weight=graphene.Float(),
        min_count=graphene.Int(),
        description="Advanced inventory list with expiry, stock level, and product filters"
    )

    all_transactions = graphene.List(
        TransactionType,
        inventory_id=graphene.ID(),
        is_import=graphene.Boolean(),
        verified=graphene.Boolean(),
        warehouse_id=graphene.ID(),
        description="Transaction history with direction and verification filtering"
    )

    # Resolvers
    def resolve_warehouse(self, info, id):
        try:
            return Warehouse.objects.get(pk=id)
        except Warehouse.DoesNotExist:
            return None

    def resolve_inventory_item(self, info, id):
        try:
            return Inventory.objects.get(pk=id)
        except Inventory.DoesNotExist:
            return None

    def resolve_all_warehouses(
        self,
        info,
        is_active=None,
        is_production=None,
        name_contains=None,
    ):
        qs = Warehouse.objects.all()

        if is_active is not None:
            qs = qs.filter(is_active=is_active)
        if is_production is not None:
            qs = qs.filter(is_production_warehouse=is_production)
        if name_contains:
            qs = qs.filter(name__icontains=name_contains)

        return qs

    def resolve_all_inventory(
        self,
        info,
        warehouse_id=None,
        product_name=None,
        perishable_only=None,
        expired=None,
        expiring_soon=None,
        low_stock=None,
        min_weight=None,
        min_count=None,
    ):
        qs = Inventory.objects.all()

        if warehouse_id:
            qs = qs.filter(warehouse=warehouse_id)
        if product_name:
            qs = qs.filter(product__product__icontains=product_name)
        if perishable_only is not None:
            qs = qs.filter(shelf_life__is_perishable=perishable_only)

        # Computed filtering
        if any([expired, expiring_soon, low_stock, min_weight, min_count]):
            filtered = []
            inv_type = InventoryType()
            for item in qs:
                is_exp = inv_type.resolve_is_expired(item.shelf_life, info) if item.shelf_life else False
                days = inv_type.resolve_days_to_expiry(item.shelf_life, info) if item.shelf_life else None
                low = inv_type.resolve_is_low_stock(item, info)
                weight = inv_type.resolve_current_quantity_weight(item, info)
                count = inv_type.resolve_current_quantity_count(item, info)

                if (expired is None or (expired and is_exp) or (not expired and not is_exp)) and \
                   (expiring_soon is None or (expiring_soon and days is not None and 0 <= days <= 7)) and \
                   (low_stock is None or low_stock == low) and \
                   (min_weight is None or weight >= min_weight) and \
                   (min_count is None or count >= min_count):
                    filtered.append(item)
            return filtered

        return qs

    def resolve_all_transactions(
        self,
        info,
        inventory_id=None,
        is_import=None,
        verified=None,
        warehouse_id=None,
    ):
        qs = Transaction.objects.all()

        if inventory_id:
            qs = qs.filter(inventory=inventory_id)
        if is_import is not None:
            qs = qs.filter(is_import=is_import)
        if verified is not None:
            qs = qs.filter(is_verified__status=verified)
        if warehouse_id:
            qs = qs.filter(inventory__warehouse=warehouse_id)

        return qs.order_by("-create_date__date")