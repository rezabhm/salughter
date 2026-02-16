# api/v1/poultry_cutting_production/return_product/constants.py
"""
Constants for PoultryCuttingReturnProduct workflow and field modification permissions.
"""

# Verification actions
ACTION_ALLOWED_VERIFICATION_STATUS = {
    "verify": [False],    # Only if not already verified
    "unverify": [True],   # Only if verified
}

# Field changes (always allowed - no workflow restriction on these)
FIELD_CHANGE_ACTIONS = [
    "change_return_type",
    "change_useful_status",
    "change_repack_status",
    "change_receiver_unit",
]