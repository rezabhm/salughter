# apps/planning/documents.py
"""
Planning module documents for the Production service.

This module defines models for production planning series and individual cells.
Used for organizing and prioritizing import/production tasks across different
types (external, warehouse, poultry cutting, etc.) in the manufacturing workflow.

Key features:
- Hierarchical structure: PlanningSeries → PlanningSeriesCell
- Priority-based ordering
- Import type categorization with controlled choices
- Audit trail via embedded DateUser
- Completion tracking for series
"""

import mongoengine as mongo
from django.utils import timezone

from apps.core.documents import DateUser
from utils.id_generator import id_generator


# Controlled choices for import/source types
IMPORT_TYPE_CHOICES = (
    ("production_external_import", "Production External Import"),
    ("production_warehouse_import", "Production Warehouse Import"),
    ("poultry_cutting_production_unit_import", "Poultry Cutting - Production Unit Import"),
    ("poultry_cutting_warehouse_import", "Poultry Cutting - Warehouse Import"),
)


class PlanningSeries(mongo.Document):
    """
    A planning series representing a batch or group of related production/import tasks.

    Acts as a container for multiple PlanningSeriesCell entries with shared context.
    Tracks overall completion status.
    """
    id = mongo.StringField(
        primary_key=True,
        default=lambda: id_generator("PlanningSeries")
    )

    # Audit trail
    create = mongo.EmbeddedDocumentField(DateUser, default=DateUser)

    # Completion flag
    is_finished = mongo.BooleanField(default=False)

    meta = {
        "collection": "planning_series",
        "indexes": [
            {"fields": ["create.date"], "name": "create_date_idx"},
            "is_finished",
        ],
        "ordering": ["-create.date"],
    }

    def __str__(self) -> str:
        status = "Finished" if self.is_finished else "In Progress"
        return f"PlanningSeries {self.id} | {status} | Created: {self.create}"


class PlanningSeriesCell(mongo.Document):
    """
    Individual cell/entry within a PlanningSeries.

    Represents a specific import or production task with priority,
    type classification, and reference to external/source document.
    """
    id = mongo.StringField(
        primary_key=True,
        default=lambda: id_generator("PlanningSeriesCell")
    )

    # Priority for scheduling/execution order (lower number = higher priority)
    priority = mongo.IntField(default=1, min_value=1)

    # Type of import/source
    import_type = mongo.StringField(
        choices=IMPORT_TYPE_CHOICES,
        required=True,
        help_text="Categorizes the source and nature of the planned task"
    )

    # Reference to external document ID (string for flexibility across systems)
    import_id = mongo.StringField(required=True)

    meta = {
        "collection": "planning_series_cell",
        "indexes": [
            "priority",
            "import_type",
            "import_id",
            # {"fields": ["series"], "name": "series_idx"},  # if relationship added
        ],
        "ordering": ["priority", "-id"],
    }

    def __str__(self) -> str:
        return (
            f"Cell {self.id} | Priority: {self.priority} | "
            f"Type: {self.get_import_type_display()} | Import ID: {self.import_id}"
        )

    def get_import_type_display(self) -> str:
        """
        Return human-readable version of import_type.

        Uses Django-style get_FOO_display() pattern for consistency.
        """
        display_map = dict(IMPORT_TYPE_CHOICES)
        return display_map.get(self.import_type, self.import_type)