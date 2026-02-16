# api/v1/production/import_product/conf.py
"""
Standard HTTP response templates for ImportProduct API operations.
"""

http_200 = {"message": "Operation completed successfully"}
http_404 = {"message": "ImportProduct not found with given id"}
http_400 = {"error": "Invalid operation for current step or status"}