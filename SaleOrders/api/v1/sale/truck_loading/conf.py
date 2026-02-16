# api/v1/sale/truck_loading/conf.py
"""
Standard HTTP response templates for TruckLoading API operations.
"""

http_200 = {"message": "Operation completed successfully"}
http_404 = {"message": "TruckLoading not found with given id"}
http_400 = {"error": "Invalid operation for current loading level"}