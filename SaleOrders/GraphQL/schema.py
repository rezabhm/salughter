# apps/graphql/schema.py
"""
Root GraphQL schema definition for the entire platform.

Serves as the single source of truth for the GraphQL API endpoint,
aggregating all domain-specific query types into a unified,
professionally structured, and well-documented schema.

This centralized approach ensures:
- Consistent API contract across all modules
- Clear separation of concerns
- Easy maintenance and extension
- Optimal performance through targeted imports
"""

import graphene

# Import all module-specific query classes
from apps.order.graphql.queries import OrdersQuery
from apps.sale.graphql.queries import SaleQuery


class Query(
    OrdersQuery,
    SaleQuery,
    graphene.ObjectType
):
    """
    Master root query type combining all available GraphQL operations.

    This inheritance-based composition pattern provides a clean,
    modular, and scalable architecture suitable for enterprise applications
    with multiple bounded contexts (Buy, Orders, Loading, etc.).

    New modules can be added simply by importing their Query class
    and including it in the inheritance tuple.
    """
    pass


# Instantiate the final executable schema
schema = graphene.Schema(query=Query)
