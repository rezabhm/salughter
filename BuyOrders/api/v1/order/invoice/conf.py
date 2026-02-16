# api/v1/orders/invoice/conf.py

"""
Shared response schema definitions for Swagger documentation.

Reusable response objects ensuring consistent API documentation
across all Invoice endpoints.
"""

http_200 = {"message": "Operation completed successfully"}
http_201 = {"message": "Invoice created successfully"}
http_404 = {"message": "Invoice not found"}
http_400 = {"error": "Bad request - validation or state error"}