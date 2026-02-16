# api/v1/poultry_cutting_production/export_product/conf.py
"""
Standard HTTP response templates for PoultryCuttingExportProduct API operations.
"""

http_200 = {"message": "Operation completed successfully"}
http_404 = {"message": "PoultryCuttingExportProduct not found with given id"}
http_400 = {"error": "Invalid operation for current verification status"}