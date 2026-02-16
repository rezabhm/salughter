# api/v1/orders/purchase_order/conf.py

"""
Shared response schema definitions for Swagger documentation.

Reusable response objects ensuring consistent documentation
across all PurchaseOrder API endpoints.
"""

http_200 = {"message": "Operation completed successfully"}
http_201 = {"message": "PurchaseOrder created successfully"}
http_404 = {"message": "PurchaseOrder not found"}
http_400 = {"error": "Bad request - validation or workflow violation"}