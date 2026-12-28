import pytest

from main.api.api_routes import ROUTE_ANALYZE, ROUTE_FORECAST, ROUTE_HEALTH, ROUTE_TREND


@pytest.mark.parametrize("body", [
    '{"period": "7y"}', '{"period": "1y", "extra": 1}', '{"period": "1y", "retail_charge_pct": "15"}',
    '{"period": "1y", "ai_overview_enabled": "yes"}', '{"period": "1y", "period": "5y"}',
    '{"period": "1y", "retail_charge_pct": NaN}', '["1y"]', "not json", "", "{}",
])
def test_a_bad_body_is_a_400_before_any_work(api_client, synthetic_market, body):
    response = api_client.post(ROUTE_ANALYZE, content=body, headers={"Content-Type": "application/json"})

    assert response.status_code == 400 and response.json()["success"] is False
    assert synthetic_market == []


def test_cross_field_rules_and_query_parameters_are_checked(api_client):
    both = {"period": "1y", "start_date": "2020-01-01"}

    assert api_client.post(ROUTE_TREND, json=both).status_code == 400
    assert api_client.post(ROUTE_FORECAST, json={"horizon_weeks": 4.5}).status_code == 400
    assert api_client.get(f"{ROUTE_HEALTH}?debug=1").status_code == 400
    assert api_client.get(ROUTE_HEALTH).status_code == 200
