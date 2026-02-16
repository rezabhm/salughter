# api/v1/production/export_product/constants.py
"""
Constants for ExportProduct workflow and field modification permissions.
"""

# Verification actions
ACTION_ALLOWED_VERIFICATION_STATUS = {
    "verify": [False],    # Only if not already verified
    "unverify": [True],   # Only if verified
}

# Field changes allowed before verification
FIELD_CHANGE_ALLOWED_STATUS = {
    "change_receiver_unit": [False],  # Before verification
    "change_product": [False],
    "change_product_information": [False],
}