import logging

from fastapi.testclient import TestClient

from main.app import create_app
from main.core.config.settings import load_settings


def test_the_app_registers_every_route():
    application = create_app()
    paths = {getattr(route, "path", "") for route in application.routes}
    for included in getattr(application, "routes", []):
        paths.update(getattr(route, "path", "") for route in getattr(included, "routes", []))

    openapi_paths = set(application.openapi()["paths"])
    assert {
        "/api/health", "/api/models", "/api/analyze", "/api/analyze/stream",
        "/api/forecast", "/api/savings", "/api/savings/data-range", "/api/savings/monthly",
    } <= openapi_paths


def test_startup_writes_systemlog_and_creates_the_audit_database(tmp_path):
    settings = load_settings()

    with TestClient(create_app(settings)) as client:
        client.get("/api/health")

    assert settings.system_log_path.exists()
    assert "started" in settings.system_log_path.read_text(encoding="utf-8")
    assert settings.audit_log_database_path.exists()


def test_the_audit_log_can_be_switched_off(monkeypatch):
    monkeypatch.setenv("GOLDINFO_AUDIT_LOG_ENABLED", "false")
    from main.core.config.settings import reset_settings_cache
    reset_settings_cache()
    settings = load_settings()

    with TestClient(create_app(settings)) as client:
        client.get("/api/health")

    assert not settings.audit_log_database_path.exists()


def test_cors_allows_the_frontend_origin_and_refuses_others(api_client):
    allowed = api_client.get("/api/health", headers={"Origin": "http://localhost:5173"})
    refused = api_client.get("/api/health", headers={"Origin": "https://evil.example"})

    assert allowed.headers["access-control-allow-origin"] == "http://localhost:5173"
    assert "access-control-allow-origin" not in refused.headers


def test_an_oversized_request_is_refused_before_reaching_a_route(api_client):
    response = api_client.post("/api/forecast", json={"padding": "x" * (2 * 1024 * 1024)})

    assert response.status_code == 413
    assert response.json()["success"] is False


def test_the_full_flow_logs_inputs_and_audits_the_request(api_client):
    response = api_client.post("/api/savings", json={"start_date": "2018-01-01"})
    settings = load_settings()
    for handler in logging.getLogger("goldinfo").handlers:
        handler.flush()
    log_text = settings.system_log_path.read_text(encoding="utf-8")

    assert response.status_code == 200
    assert 'INPUT POST /api/savings' in log_text and '"start_date":"2018-01-01"' in log_text
    assert response.headers["x-request-id"] in log_text
    assert response.json()["responseDetails"]["requestId"] == response.headers["x-request-id"]
