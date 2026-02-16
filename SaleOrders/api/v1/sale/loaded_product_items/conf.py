# api/v1/sale/loaded_product_item/conf.py
"""
Standard HTTP response templates for LoadedProductItem API operations.
"""

http_200 = {"message": "Operation completed successfully"}
http_404 = {"message": "LoadedProductItem not found with given id"}
http_400 = {"error": "Modification not allowed at current loading stage"}