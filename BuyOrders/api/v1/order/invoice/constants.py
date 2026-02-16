# api/v1/orders/invoice/constants.py

"""
Constants module for Invoice workflow and action management.

Centralizes status values, action permissions, and response messages
to ensure consistency and maintainability across the Invoice API.
"""

INVOICE_STATUS = {
    "DRAFT": "draft",
    "ISSUED": "issued",
    "PARTIALLY_PAID": "partially_paid",
    "PAID": "paid",
    "CANCELLED": "cancelled",
}

ACTION_ALLOWED_STATUS = {
    "add_purchase_orders": ["draft", "issued"],
    "mark_as_paid": ["issued", "partially_paid"],
    "mark_as_unpaid": ["paid", "partially_paid"],
    "cancel_invoice": ["draft", "issued"],
}