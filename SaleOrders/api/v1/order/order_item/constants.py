# api/v1/orders/order_item/constants.py
"""
Constants for OrderItem field modification permissions.

Since OrderItem has no workflow status, all change actions are allowed
as long as the parent Order is in a modifiable state (controlled at business logic level).
This file is kept for structural consistency with other modules.
"""

# Actions that modify specific fields
CHANGE_ACTIONS = [
    "change_product",
    "change_quantity",   # alias for number
    "change_weight",
]

# For future use: if we add restrictions based on parent Order status
ACTION_ALLOWED_PARENT_STATUS = {
    "change_product": ["pending_attachment", "attachment_confirmed"],
    "change_quantity": ["pending_attachment", "attachment_confirmed"],
    "change_weight": ["pending_attachment", "attachment_confirmed"],
}