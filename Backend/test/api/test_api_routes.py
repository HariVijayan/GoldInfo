import re

from main.api import api_routes


def test_every_route_lives_under_the_api_prefix():
    routes = [value for name, value in vars(api_routes).items() if name.startswith("ROUTE_")]

    assert routes and all(route.startswith("/api/") for route in routes)


def test_routes_are_unique_and_well_formed():
    routes = [value for name, value in vars(api_routes).items() if name.startswith("ROUTE_")]

    assert len(routes) == len(set(routes))
    assert all(re.fullmatch(r"/api(/[a-z-]+)+", route) for route in routes)


def test_known_paths_match_the_frontend_mirror():
    assert api_routes.ROUTE_ANALYZE_STREAM == "/api/analyze/stream"
    assert api_routes.ROUTE_SAVINGS_MONTHLY == "/api/savings/monthly"
    assert api_routes.ROUTE_SAVINGS_DATA_RANGE == "/api/savings/data-range"
