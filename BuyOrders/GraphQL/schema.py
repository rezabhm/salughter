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

from apps.buy.graphql.queries import ProductionOrderQuery
from apps.orders.graphql.queries import OrdersQuery


class Query(ProductionOrderQuery, OrdersQuery, graphene.ObjectType):
    """
    Master root query type combining all available GraphQL operations.

    This inheritance-based composition pattern provides a clean,
    modular, and scalable architecture suitable for enterprise applications
    with multiple bounded contexts.
    """
    pass


# Instantiate the final executable schema
schema = graphene.Schema(query=Query)