# api/v1/core/car/constants.py
"""
Constants for custom actions on Car model.
Comprehensive coverage of all possible granular operations.
"""

ACTION_CHANGE_PREFIX_NUMBER = "change_prefix_number"
ACTION_CHANGE_ALPHABET = "change_alphabet"
ACTION_CHANGE_POSTFIX_NUMBER = "change_postfix_number"
ACTION_CHANGE_CITY = "change_city"
ACTION_TOGGLE_HAS_REFRIGERATOR = "toggle_has_refrigerator"
ACTION_SET_HAS_REFRIGERATOR = "set_has_refrigerator"
ACTION_CHANGE_PRODUCT_CATEGORY = "change_product_category"
ACTION_TOGGLE_REPETITIVE = "toggle_repetitive"
ACTION_SET_REPETITIVE = "set_repetitive"
ACTION_CHANGE_DRIVER = "change_driver"
ACTION_REMOVE_DRIVER = "remove_driver"
ACTION_CHANGE_PLATE = "change_plate"  # Bulk change all plate parts
ACTION_CHANGE_ALL_BASIC = "change_all_basic"  # All changeable fields at once