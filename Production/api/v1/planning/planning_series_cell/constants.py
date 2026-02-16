# api/v1/planning/planning_series_cell/constants.py
"""
Constants for PlanningSeriesCell field modification permissions.

Changes are restricted if the parent PlanningSeries is finished
(to maintain data integrity after completion).
"""

# Actions allowed only when parent series is not finished
CHANGE_ACTIONS = [
    "change_priority",
    "change_import_type",
    "change_import_id",
]