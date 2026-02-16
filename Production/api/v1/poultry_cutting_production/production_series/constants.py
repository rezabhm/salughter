# api/v1/poultry_cutting_production/production_series/constants.py
"""
Constants for PoultryCuttingProductionSeries workflow and field modification permissions.

Centralizes all business rules for status transitions and field changes.
"""

# Workflow status transitions
WORKFLOW_ACTION_ALLOWED_STATUS = {
    "start": ["pending"],
    "finish": ["started"],
    "restart": ["finished"],  # Optional: allow restarting a mistakenly finished series
}

# Field modification permissions
FIELD_CHANGE_ALLOWED_STATUS = {
    "change_product_owner": ["pending", "started"],
}