# api/v1/orders/order/constants.py
"""
Constants for Order workflow statuses and action permissions.

Centralizes all status strings and defines permitted actions per status
to prevent hardcoding and ensure consistent business rules across the API.
"""

ORDER_STATUS = {
    "PENDING_ATTACHMENT": "pending_attachment",      # Derived state
    "ATTACHMENT_CONFIRMED": "attachment_confirmed",  # Derived state
    "PENDING_VERIFICATION": "pending_verification",  # Derived state
    "VERIFIED": "verified",
    "CANCELLED": "cancelled",
}

# Mapping of actions to allowed current workflow states
# States are derived from CheckStatus fields
ACTION_ALLOWED_STATUS = {
    "attachment_status": ["pending_attachment", "attachment_confirmed"],
    "verified": ["attachment_confirmed", "pending_verification", "verified"],
    "cancelled": [
        "pending_attachment",
        "attachment_confirmed",
        "pending_verification",
        "verified",
    ],

    "change_customer": ["pending_attachment"],
    "change_car": ["pending_attachment", "attachment_confirmed"],
}