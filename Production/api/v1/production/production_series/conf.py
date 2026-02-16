# api/v1/production/production_series/conf.py
"""
Standard HTTP response templates for ProductionSeries API operations.
"""

http_200 = {"message": "Operation completed successfully"}
http_404 = {"message": "ProductionSeries not found with given id"}
http_400 = {"error": "Invalid operation for current production status"}