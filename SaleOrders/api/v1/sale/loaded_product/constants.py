# api/v1/sale/loaded_product/constants.py
"""
Constants for LoadedProduct modification permissions.

Changes are restricted based on the current level of the parent TruckLoading.
This ensures data integrity during the loading/unloading workflow.
"""

# Allowed actions and corresponding permitted TruckLoading levels
ACTION_ALLOWED_LOADING_LEVEL = {
    "change_product": ["entrance", "first_weighting"],
    "change_price": ["entrance", "first_weighting"],
    "change_pricing_basis": ["entrance", "first_weighting"],
    "change_car": ["entrance"],  # Only before first weighing
}