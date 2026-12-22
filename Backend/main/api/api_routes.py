"""
Central registry of every backend URL path.

The routers register their handlers against these constants, and the
frontend mirrors them in Frontend/src/api/apiRoutes.ts. Change a path here
first, then update the frontend mirror.
"""

API_PREFIX = "/api"

ROUTE_HEALTH = f"{API_PREFIX}/health"

ROUTE_MODELS = f"{API_PREFIX}/models"

ROUTE_ANALYZE = f"{API_PREFIX}/analyze"
ROUTE_ANALYZE_STREAM = f"{API_PREFIX}/analyze/stream"

ROUTE_TREND = f"{API_PREFIX}/trend"
ROUTE_TREND_STREAM = f"{API_PREFIX}/trend/stream"

ROUTE_FORECAST = f"{API_PREFIX}/forecast"
ROUTE_FORECAST_STREAM = f"{API_PREFIX}/forecast/stream"

ROUTE_SAVINGS = f"{API_PREFIX}/savings"
ROUTE_SAVINGS_STREAM = f"{API_PREFIX}/savings/stream"
ROUTE_SAVINGS_DATA_RANGE = f"{API_PREFIX}/savings/data-range"

ROUTE_SAVINGS_MONTHLY = f"{API_PREFIX}/savings/monthly"
ROUTE_SAVINGS_MONTHLY_STREAM = f"{API_PREFIX}/savings/monthly/stream"
