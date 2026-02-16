# api/v1/poultry_cutting_production/import_product/conf.py
"""
Standard HTTP response templates for PoultryCuttingImportProduct API operations.
"""

http_200 = {"message": "Operation completed successfully"}
http_404 = {"message": "PoultryCuttingImportProduct not found with given id"}
http_400 = {"error": "Invalid operation for current status"}