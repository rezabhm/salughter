# api/v1/poultry_cutting_production/export_product/constants.py
"""
Constants for PoultryCuttingExportProduct workflow actions.

Defines allowed verification actions based on current status.
"""

# Verification actions and their allowed current states
ACTION_ALLOWED_STATUS = {
    "verify": [False],        # Only if not already verified
    "unverify": [True],       # Optional future action (if needed)
}