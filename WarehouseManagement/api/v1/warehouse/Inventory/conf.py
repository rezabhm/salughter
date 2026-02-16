# api/v1/warehouse/inventory/conf.py
"""
Standard HTTP response templates for Inventory API operations.
"""

http_200 = {"message": "Operation completed successfully"}
http_404 = {"message": "Inventory record not found with given id"}
http_400 = {"error": "Invalid operation (e.g., negative quantity, expired stock adjustment)"}