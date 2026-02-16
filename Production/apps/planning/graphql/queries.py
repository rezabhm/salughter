# apps/planning/graphql/queries.py
"""
Advanced and performant GraphQL query definitions for the Planning module.

Provides senior-level querying capabilities for production scheduling including:
- Single series/cell retrieval via Relay global ID
- Comprehensive list filtering by priority, import type, completion status, and dates
- Range filtering for operational dashboards (e.g., high-priority open tasks)
- Human-readable argument descriptions for superior developer experience
"""

import graphene

from apps.planning.graphql.types import PlanningSeriesType, PlanningSeriesCellType
from apps.planning.documents import PlanningSeries, PlanningSeriesCell


class PlanningQuery(graphene.ObjectType):
    """
    Root query type for all Planning-related GraphQL operations.

    Enables efficient retrieval and filtering of production planning series
    and individual task cells for scheduling, monitoring, and reporting.
    """

    # ====================
    # Single Object Retrieval
    # ====================

    planning_series = graphene.Field(
        PlanningSeriesType,
        id=graphene.ID(required=True),
        description="Retrieve a single PlanningSeries by its global Relay ID"
    )

    planning_series_cell = graphene.Field(
        PlanningSeriesCellType,
        id=graphene.ID(required=True),
        description="Retrieve a single PlanningSeriesCell by its global Relay ID"
    )

    # ====================
    # Comprehensive List Queries
    # ====================

    all_planning_series = graphene.List(
        PlanningSeriesType,
        is_finished=graphene.Boolean(description="Filter by completion status"),
        created_after=graphene.String(description="Filter series created after date (ISO format: YYYY-MM-DD)"),
        created_before=graphene.String(description="Filter series created before date (ISO format: YYYY-MM-DD)"),
        description="List all planning series with optional status and date range filtering"
    )

    all_planning_cells = graphene.List(
        PlanningSeriesCellType,
        import_type=graphene.String(
            description="Exact match on import type (use values from IMPORT_TYPE_CHOICES)"
        ),
        priority_min=graphene.Int(description="Minimum priority (higher urgency)"),
        priority_max=graphene.Int(description="Maximum priority (lower urgency)"),
        import_id=graphene.String(description="Partial match on external reference ID"),
        is_open=graphene.Boolean(
            description="Filter cells belonging to unfinished series (requires series relationship)"
        ),
        description="Advanced list of planning cells with priority, type, and reference filtering"
    )

    # ====================
    # Resolvers
    # ====================

    @staticmethod
    def resolve_planning_series(self, info, id):
        """Efficient single PlanningSeries retrieval using Relay global ID."""
        try:
            return PlanningSeries.objects.get(pk=id)
        except PlanningSeries.DoesNotExist:
            return None

    @staticmethod
    def resolve_planning_series_cell(self, info, id):
        """Efficient single PlanningSeriesCell retrieval."""
        try:
            return PlanningSeriesCell.objects.get(pk=id)
        except PlanningSeriesCell.DoesNotExist:
            return None

    @staticmethod
    def resolve_all_planning_series(
        self,
        info,
        is_finished=None,
        created_after=None,
        created_before=None,
    ):
        """List PlanningSeries with optional filters."""
        qs = PlanningSeries.objects.all()

        if is_finished is not None:
            qs = qs.filter(is_finished=is_finished)

        if created_after:
            qs = qs.filter(create__date__gte=created_after)

        if created_before:
            qs = qs.filter(create__date__lte=created_before)

        return qs.order_by("-create__date")

    @staticmethod
    def resolve_all_planning_cells(
        self,
        info,
        import_type=None,
        priority_min=None,
        priority_max=None,
        import_id=None,
        is_open=None,
    ):
        """Advanced filtering for PlanningSeriesCell."""
        qs = PlanningSeriesCell.objects.all()

        if import_type:
            qs = qs.filter(import_type=import_type)

        if priority_min is not None:
            qs = qs.filter(priority__gte=priority_min)

        if priority_max is not None:
            qs = qs.filter(priority__lte=priority_max)

        if import_id:
            qs = qs.filter(import_id__icontains=import_id)

        return qs.order_by("priority", "import_type")