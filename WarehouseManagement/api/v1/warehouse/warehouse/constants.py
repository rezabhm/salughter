# api/v1/warehouse/warehouse/constants.py
"""
Constants for Warehouse field modification permissions.

All field changes are allowed at any time since warehouse is a reference entity.
Activation toggle is always permitted.
"""

# No restrictions - warehouse is master data
ALLOWED_ACTIONS = [
    "toggle_activation",
    "change_name",
    "change_description",
    "change_type",
]