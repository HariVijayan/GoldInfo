import logging

import pytest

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


def test_startup_writes_the_system_log_with_the_project_name():
    settings = load_settings()

    with TestClient(create_app(settings)) as client:
        client.get("/api/health")

    log_text = settings.system_log_path.read_text(encoding="utf-8")
    assert "Gold Trends API 1.0.0 started" in log_text
    assert "stopped" in log_text


def test_there_is_no_audit_database_any_more():
    settings = load_settings()

    with TestClient(create_app(settings)) as client:
        client.get("/api/health")

    assert [path.name for path in settings.log_directory.iterdir()] == ["systemlog.txt"]


def test_cors_allows_the_frontend_origin_and_refuses_others(api_client):
    allowed = api_client.get("/api/health", headers={"Origin": "http://localhost:5173"})
    refused = api_client.get("/api/health", headers={"Origin": "https://evil.example"})

    assert allowed.headers["access-control-allow-origin"] == "http://localhost:5173"
    assert "access-control-allow-origin" not in refused.headers


def test_an_oversized_request_is_refused_before_reaching_a_route(api_client):
    response = api_client.post("/api/forecast", json={"padding": "x" * (2 * 1024 * 1024)})

    assert response.status_code == 413
    assert response.json()["success"] is False


def test_the_full_flow_logs_the_inputs_with_the_request_id(api_client):
    response = api_client.post("/api/savings", json={"start_date": "2018-01-01"})
    settings = load_settings()
    for handler in logging.getLogger("app").handlers:
        handler.flush()
    log_text = settings.system_log_path.read_text(encoding="utf-8")

    assert response.status_code == 200
    assert 'INPUT POST /api/savings' in log_text and '"start_date":"2018-01-01"' in log_text
    assert response.headers["x-request-id"] in log_text
    assert response.json()["responseDetails"]["requestId"] == response.headers["x-request-id"]


def test_api_docs_are_not_served_and_addresses_are_not_logged(api_client):
    assert [api_client.get(path).status_code for path in ("/docs", "/redoc", "/openapi.json")] == [404] * 3
    api_client.get("/api/health")

    from main.core.config.settings import get_settings

    log_text = get_settings().system_log_path.read_text(encoding="utf-8")
    assert "INPUT GET /api/health" in log_text and "testclient" not in log_text


def test_the_rate_limit_answers_429_with_cors_headers(monkeypatch, synthetic_market):
    from fastapi.testclient import TestClient

    from main.app import create_app
    from main.core.config.settings import reset_settings_cache

    monkeypatch.setenv("APP_RATE_LIMIT_LOOKUPS_PER_MINUTE", "1")
    reset_settings_cache()
    origin = {"Origin": "http://localhost:5173"}
    with TestClient(create_app()) as client:
        client.get("/api/health", headers=origin)
        response = client.get("/api/health", headers=origin)

    assert response.status_code == 429
    assert response.headers["access-control-allow-origin"] == origin["Origin"]


@pytest.mark.parametrize("path", ["/api/analyze", "/api/analyze/stream"])
def test_a_full_server_answers_429_and_frees_the_slot_afterwards(api_client, path):
    from main.core.security import run_slots

    body = {"period": "1mo", "ai_overview_enabled": False}
    run_slots.configure_run_slots(1)
    release = run_slots.acquire_run_slot()
    assert api_client.post(path, json=body).status_code == 429
    release()

    assert api_client.post(path, json=body).status_code == 200
    assert api_client.post(path, json=body).status_code == 200


def test_the_kill_switch_means_ollama_is_never_contacted(monkeypatch, synthetic_market):
    import socket

    from fastapi.testclient import TestClient

    from main.app import create_app
    from main.core.config.settings import reset_settings_cache
    from main.core.errors.application_errors import ModelProviderUnavailableError
    from main.core.llm.llm_gateway import check_llm_availability
    from main.core.llm.model_pipelines import build_ollama_client

    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    listener.listen()
    listener.setblocking(False)
    monkeypatch.setenv("OLLAMA_HOST", f"http://127.0.0.1:{listener.getsockname()[1]}")
    monkeypatch.setenv("APP_AI_OVERVIEW_ENABLED", "false")
    reset_settings_cache()
    wants_ai = {"ai_overview_enabled": True, "model": "qwen2.5:1.5b"}
    runs = {
        "/api/analyze": {"period": "1y"},
        "/api/forecast": {"horizon_weeks": 4},
        "/api/savings": {},
        "/api/savings/monthly": {},
    }

    with TestClient(create_app()) as client:
        for path, body in runs.items():
            for url in (path, f"{path}/stream"):
                response = client.post(url, json={**body, **wants_ai})
                assert response.status_code == 200, url
                assert "ADMIN_DISABLED" in response.text, url
        assert client.get("/api/models").json()["otherData"]["models"] == []

    assert check_llm_availability("qwen2.5:1.5b").pipeline is None
    with pytest.raises(ModelProviderUnavailableError):
        build_ollama_client()
    with pytest.raises(BlockingIOError):  # nothing ever connected
        listener.accept()
    listener.close()
