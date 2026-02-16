# api/v1/sale/loaded_product_item/constants.py
"""
Constants for LoadedProductItem modification permissions.

Changes to quantity/weight details are only allowed before final weighing
to maintain data integrity during the truck loading process.
"""

# Allowed actions based on parent TruckLoading level
ACTION_ALLOWED_LOADING_LEVEL = {
    "change_weight": ["entrance", "first_weighting"],
    "change_quantity": ["entrance", "first_weighting"],
}