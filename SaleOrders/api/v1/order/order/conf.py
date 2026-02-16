# api/v1/orders/order/conf.py
"""
Standard HTTP response templates for Order API operations.
"""

http_200 = {"message": "Operation completed successfully"}
http_404 = {"message": "Order not found with given id"}
http_400 = {"error": "Invalid operation for current order status"}