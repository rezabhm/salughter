# api/v1/poultry_cutting_production/import_product/constants.py
"""
Constants for PoultryCuttingImportProduct workflow actions.

Defines allowed actions based on current verification/cancellation state.
"""

ACTION_ALLOWED_STATUS = {
    "verify": [False],    # Only if not already verified
    "cancel": [False],    # Only if not already cancelled
}