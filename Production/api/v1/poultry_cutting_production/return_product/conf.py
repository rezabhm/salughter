# api/v1/poultry_cutting_production/return_product/conf.py
"""
Standard HTTP response templates for PoultryCuttingReturnProduct API operations.
"""

http_200 = {"message": "Operation completed successfully"}
http_404 = {"message": "PoultryCuttingReturnProduct not found with given id"}
http_400 = {"error": "Invalid operation for current return status"}