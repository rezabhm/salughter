# api/v1/core/bank_account/conf.py

"""
Shared response schema definitions for Swagger documentation.

Reusable response objects to maintain consistent API documentation across endpoints.
"""

http_200 = {'message': 'operation completed successfully'}
http_201 = {'message': 'Bank account created successfully'}
http_404 = {'message': 'Bank account not found'}
http_400 = {'error': 'Bad request - validation failed'}