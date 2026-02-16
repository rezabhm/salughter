# api/v1/accounts/contact/constants.py
"""
Centralized constants for the Contact API.

Defines action names to avoid magic strings.
"""

ACTION_CHANGE_NAME = "change_name"
ACTION_ADD_UNITS = "add_units"
ACTION_REMOVE_UNITS = "remove_units"
ACTION_REPLACE_UNITS = "replace_units"
ACTION_CLEAR_UNITS = "clear_units"
ACTION_ADD_UNIT = "add_unit"
ACTION_REMOVE_UNIT = "remove_unit"

ADMIN_ONLY_CUSTOM_ACTIONS = {
    ACTION_CHANGE_NAME,
    ACTION_ADD_UNITS,
    ACTION_REMOVE_UNITS,
    ACTION_REPLACE_UNITS,
    ACTION_CLEAR_UNITS,
    ACTION_ADD_UNIT,
    ACTION_REMOVE_UNIT,
}