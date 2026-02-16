# api/v1/sale/loaded_product/conf.py
"""
Standard HTTP response templates for LoadedProduct API operations.
"""

http_200 = {"message": "Operation completed successfully"}
http_404 = {"message": "LoadedProduct not found with given id"}
http_400 = {"error": "Invalid operation for current loading status"}