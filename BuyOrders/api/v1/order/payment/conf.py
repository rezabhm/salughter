# api/v1/orders/payment/conf.py

"""
Shared response schema definitions for Swagger documentation.

Reusable response objects to ensure consistent API documentation
across all Payment endpoints.
"""

http_200 = {"message": "Operation completed successfully"}
http_201 = {"message": "Payment created successfully"}
http_404 = {"message": "Payment not found"}
http_400 = {"error": "Bad request - validation or business rule violation"}