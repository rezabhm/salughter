# api/v1/warehouse/transaction/conf.py
"""
Standard HTTP response templates for Transaction API operations.
"""

http_200 = {"message": "Operation completed successfully"}
http_404 = {"message": "Transaction not found with given id"}
http_400 = {"error": "Invalid operation (e.g., inactive warehouse, already verified)"}