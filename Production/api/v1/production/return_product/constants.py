# api/v1/production/return_product/constants.py
"""
Constants for ReturnProduct workflow and field modification permissions.
"""

ACTION_ALLOWED_VERIFICATION_STATUS = {
    "verify": [False],
    "unverify": [True],
}

# Field changes allowed before verification
FIELD_CHANGE_ALLOWED_STATUS = {
    "change_return_type": [False],
    "change_receiver_unit": [False],
    "change_useful_status": [False],
    "change_repack_status": [False],
}