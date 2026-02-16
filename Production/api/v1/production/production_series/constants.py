# api/v1/production/production_series/constants.py
"""
Constants for ProductionSeries workflow and field modification permissions.
"""

# Workflow status transitions
WORKFLOW_ACTION_ALLOWED_STATUS = {
    "start": ["pending"],
    "finish": ["started"],
    "restart": ["finished"],  # Allow correcting mistaken finish
}

# Field changes
FIELD_CHANGE_ALLOWED_STATUS = {
    "change_product_owner": ["pending", "started"],
}