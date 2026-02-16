# api/v1/warehouse/transaction/constants.py
"""
Constants for Transaction workflow and field modification permissions.
"""

# Verification actions
ACTION_ALLOWED_VERIFICATION_STATUS = {
    "verify": [False],    # Only if not verified
    "unverify": [True],   # Only if verified
}

# Field changes allowed before verification
FIELD_CHANGE_ALLOWED_STATUS = {
    "change_quantity": [False],
    "change_storage_location": [False],
    "add_description": [False],
}