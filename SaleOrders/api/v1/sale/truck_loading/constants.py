# api/v1/sale/truck_loading/constants.py
"""
Constants for TruckLoading workflow levels and action permissions.

Centralizes business rules for allowed transitions and field modifications
to ensure data integrity throughout the loading/unloading process.
"""

TRUCK_LOADING_LEVELS = {
    "ENTRANCE": "entrance",
    "FIRST_WEIGHTING": "first_weighting",
    "LAST_WEIGHTING": "last_weighting",
    "EXIT": "exit",
    "CANCEL": "cancel",
}

# Workflow transition actions and their required current level
WORKFLOW_ACTION_ALLOWED_LEVEL = {
    "first_weighting": ["entrance"],
    "last_weighting": ["first_weighting"],
    "exit": ["last_weighting"],
    "cancel": ["entrance", "first_weighting", "last_weighting"],
}

# Field modification actions and allowed levels
FIELD_CHANGE_ALLOWED_LEVEL = {
    "change_car": ["entrance"],
    "change_buyer": ["entrance", "first_weighting"],
}