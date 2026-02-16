# api/v1/planning/planning_series/conf.py
"""
Standard HTTP response templates for PlanningSeries API operations.
"""

http_200 = {"message": "Operation completed successfully"}
http_404 = {"message": "PlanningSeries not found with given id"}
http_400 = {"error": "Invalid operation for current series status"}