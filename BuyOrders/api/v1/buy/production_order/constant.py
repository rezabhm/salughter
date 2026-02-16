# api/v1/buy/production_order/constants.py

"""
Constants for ProductionOrder workflow statuses and action permissions.

This module centralizes all string values related to order statuses and
defines which actions are allowed in each status to avoid hard-coding
throughout the codebase.
"""

PRODUCTION_ORDER_STATUS = {
    "PENDING_VERIFIED": "pending for verified",
    "PENDING_RECEIVED": "pending for received",
    "PENDING_FINISHED": "pending for finished",
    "UNVERIFIED": "unverified",
    "UNRECEIVED": "unreceived",
    "UNFINISHED": "unfinished",
    "DONE": "done",
    "CANCELLED": "cancelled",
}

# Mapping of actions to the list of statuses in which they are permitted
ACTION_ALLOWED_STATUS = {
    "verified": ["pending for verified"],
    "received": ["pending for received"],
    "finished": ["pending for finished"],
    "done": ["pending for finished", "unfinished"],
    "cancelled": [
        "pending for verified",
        "unverified",
        "pending for received",
        "unreceived",
        "pending for finished",
        "unfinished",
    ],

    "change_car": ["pending for verified", "unverified"],
    "change_order_information": ["pending for verified", "unverified"],
    "change_required": [
        "pending for verified",
        "unverified",
        "pending for received",
        "unreceived",
    ],
    "change_weight": ["pending for finished", "unfinished", "done"],
    "change_quality": ["pending for finished", "unfinished", "done"],
    "change_price": ["done"],
}