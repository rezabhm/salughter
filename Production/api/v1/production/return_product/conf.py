# api/v1/production/return_product/conf.py
"""
Standard HTTP response templates for ReturnProduct API operations.
"""

http_200 = {"message": "Operation completed successfully"}
http_404 = {"message": "ReturnProduct not found with given id"}
http_400 = {"error": "Invalid operation for current verification status"}