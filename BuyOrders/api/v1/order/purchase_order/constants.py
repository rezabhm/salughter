# api/v1/orders/purchase_order/constants.py

"""
Constants module for PurchaseOrder workflow management.

Centralizes all status strings and defines action-to-status permission rules
to enforce strict workflow validation and improve maintainability.
"""

PURCHASE_ORDER_STATUS = {
    "PENDING_FINANCE": "pending for approved by financial department",
    "PENDING_PURCHASER": "pending for approved by purchaser",
    "PENDING_PURCHASED": "pending for purchased",
    "PENDING_RECEIVED": "pending for received",
    "ADD_TO_FACTOR": "add to factor",
    "DONE": "done",
    "REJECTED_FINANCE": "rejected by financial",
    "REJECTED_PURCHASER": "rejected by purchaser",
    "PURCHASED_FAILED": "purchased failed",
    "RECEIVED_FAILED": "received failed",
    "CANCELLED": "cancelled",
}

ACTION_ALLOWED_STATUS = {
    "approved_by_finance": ["pending for approved by financial department"],
    "approved_by_purchaser": ["pending for approved by purchaser"],
    "purchased": ["pending for purchased"],
    "received": ["pending for received"],
    "done": ["add to factor"],
    "cancelled": [
        "pending for approved by financial department",
        "pending for approved by purchaser",
        "pending for purchased",
        "pending for received",
        "add to factor",
    ],
}