# api/v1/production/export_product/conf.py
"""
Standard HTTP response templates for ExportProduct API operations.
"""

http_200 = {"message": "Operation completed successfully"}
http_404 = {"message": "ExportProduct not found with given id"}
http_400 = {"error": "Invalid operation for current verification status"}