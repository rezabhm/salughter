# apps/graphql/schema.py
import graphene

from apps.planning.graphql.queries import PlanningQuery
from apps.poultry_cutting_production.graphql.queries import PoultryCuttingQuery
from apps.production.graphql.queries import ProductionQuery


class Query(

    PlanningQuery,
    PoultryCuttingQuery,
    ProductionQuery,
    graphene.ObjectType
):
    pass


schema = graphene.Schema(query=Query)
