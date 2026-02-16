# api/v1/planning/planning_series/constants.py
"""
Constants for PlanningSeries workflow actions and status permissions.

Centralizes business rules to prevent hardcoding and ensure consistent
behavior across the API.
"""

# Workflow action permissions
ACTION_ALLOWED_STATUS = {
    "finished": [False],  # Only allowed if is_finished == False
}