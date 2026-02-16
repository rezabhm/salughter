# api/v1/warehouse/warehouse/conf.py
"""
Standard HTTP response templates for Warehouse API operations.
"""

http_200 = {"message": "Operation completed successfully"}
http_404 = {"message": "Warehouse not found with given id"}
http_400 = {"error": "Invalid operation (e.g., duplicate name, inactive warehouse modification)"}