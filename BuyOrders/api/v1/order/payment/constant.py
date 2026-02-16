# api/v1/orders/payment/constants.py

"""
Constants module for Payment workflow and action management.

Defines implicit status derivations and action permission rules
to support business logic validation in the Payment API.
"""

PAYMENT_STATUS = {
    "PENDING": "pending",
    "CONFIRMED": "confirmed",
    "CANCELLED": "cancelled",
    "REFUNDED": "refunded",
}

ACTION_ALLOWED_STATUS = {
    "confirm_payment": ["pending"],
    "cancel_payment": ["pending", "confirmed"],
    "refund_payment": ["confirmed"],
    "attach_to_invoice": ["pending", "confirmed"],
}