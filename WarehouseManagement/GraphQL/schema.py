import graphene

from apps.warehouse.graphql.queries import WarehouseQuery


class Query(
    WarehouseQuery,
    graphene.ObjectType
):
    pass


schema = graphene.Schema(query=Query)
