# api/v1/production/import_product/constants.py
"""
Constants for ImportProduct and ImportProductFromWareHouse workflow permissions.

Defines allowed actions based on current level/status.
"""

# Step progression for vehicle import (1 → 7)
STEP_TRANSITION_ALLOWED_LEVEL = {
    1: [None],
    2: [1],
    3: [2],
    4: [3],
    5: [4],
    6: [5],
    7: [6],
}

# Workflow status actions
STATUS_ACTION_ALLOWED = {
    "planned": [False],
    "verify": [False],
    "cancel": [False],  # Can cancel unless already cancelled
}