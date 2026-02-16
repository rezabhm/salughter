# api/v1/poultry_cutting_production/production_series/conf.py
"""
Standard HTTP response templates for PoultryCuttingProductionSeries API operations.
"""

http_200 = {"message": "Operation completed successfully"}
http_404 = {"message": "PoultryCuttingProductionSeries not found with given id"}
http_400 = {"error": "Invalid operation for current production status"}