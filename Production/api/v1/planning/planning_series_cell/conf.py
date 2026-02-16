# api/v1/planning/planning_series_cell/conf.py
"""
Standard HTTP response templates for PlanningSeriesCell API operations.
"""

http_200 = {"message": "Operation completed successfully"}
http_404 = {"message": "PlanningSeriesCell not found with given id"}
http_400 = {"error": "Modification not allowed (series may be finished)"}