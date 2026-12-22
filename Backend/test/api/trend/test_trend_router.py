from main.api.api_routes import ROUTE_TREND


def test_the_endpoint_validates_the_threshold_and_answers(api_client, monkeypatch):
    monkeypatch.setattr("main.services.trend.trend_service.fetch_news_articles", lambda *arguments: [])

    assert api_client.post(ROUTE_TREND, json={"period": "1y", "threshold_pct": 99}).status_code == 422
    response = api_client.post(ROUTE_TREND, json={"period": "1y", "ai_overview_enabled": False})
    assert response.status_code == 200 and "periods" in response.text
