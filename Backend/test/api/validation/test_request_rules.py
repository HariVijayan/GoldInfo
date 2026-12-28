from main.api.validation.request_rules import REQUEST_RULES
from main.app import create_app


def test_every_api_route_has_rules():
    for route in create_app().routes:
        if getattr(route, "path", "").startswith("/api/"):
            for method in route.methods - {"HEAD", "OPTIONS"}:
                assert (method, route.path) in REQUEST_RULES, (method, route.path)
