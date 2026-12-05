def test_health_reports_the_service_in_the_standard_format(api_client):
    response = api_client.get("/api/health")
    body = response.json()

    assert response.status_code == 200 and body["success"] is True
    assert body["otherData"]["status"] == "ok"
    assert body["otherData"]["service"] == "GoldInfo API"
    assert body["responseDetails"]["code"] == "HEALTH_OK"
