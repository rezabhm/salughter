# api/v1/core/bank_account/constants.py

"""
Constants module for BankAccount management.

This module centralizes any constant values used across the BankAccount API.
Currently minimal due to the simplicity of the model, but maintained for structural
consistency with other API modules and future extensibility.
"""

# Potential status values if workflow or state management is added later
BANK_ACCOUNT_STATUS = {
    "ACTIVE": "active",
    "INACTIVE": "inactive",
    "SUSPENDED": "suspended",
}