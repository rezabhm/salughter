# api/v1/orders/order_item/conf.py
"""
Standard HTTP response templates for OrderItem API operations.
"""

http_200 = {"message": "Operation completed successfully"}
http_404 = {"message": "OrderItem not found with given id"}
http_400 = {"error": "Invalid operation or data"}