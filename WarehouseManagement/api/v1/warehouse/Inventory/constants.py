# api/v1/warehouse/inventory/constants.py
"""
Constants for Inventory field modification and stock actions.

Centralizes business rules for stock adjustments and transfers.
"""

# Actions that modify quantity
QUANTITY_ADJUSTMENT_ACTIONS = [
    "increase_stock",
    "decrease_stock",
    "set_stock",
]

# Transfer and status actions
ACTION_ALLOWED = [
    "transfer_to_warehouse",
    "expire_stock",
    "repack_stock",
]