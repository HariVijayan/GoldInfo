import json
import logging

import pytest
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from fastapi.testclient import TestClient

from main.core.config.settings import load_settings
from main.core.errors.exception_handlers import register_exception_handlers
from main.core.logging.audit_log_store import AuditLogStore
from main.core.logging.request_logging_middleware import RequestLoggingMiddleware
from main.core.logging.system_logging import ROOT_LOGGER_NAME, configure_system_logging


@pytest.fixture
def logged_app(tmp_path):
    settings = load_settings()
    log_path = configure_system_logging(settings)
    audit_store = AuditLogStore(tmp_path / "audit.sqlite3")
    audit_store.initialize()

    application = FastAPI()
    application.add_middleware(
        RequestLoggingMiddleware, maximum_request_body_bytes=200, audit_log_store=audit_store
    )
    register_exception_handlers(application)

    @application.post("/echo")
    def echo(payload: dict):
        return payload

    @application.get("/crash")
    def crash():
        raise RuntimeError("boom")

    @application.get("/stream")
    def stream():
        def chunks():
            yield "one\n"
            yield "two\n"
        return StreamingResponse(chunks(), media_type="text/plain")

    def read_log() -> str:
        for handler in logging.getLogger(ROOT_LOGGER_NAME).handlers:
            handler.flush()
        return log_path.read_text(encoding="utf-8")

    return TestClient(application, raise_server_exceptions=False), read_log, audit_store


def test_every_response_gets_a_request_id_and_security_headers(logged_app):
    client, _, _ = logged_app
    response = client.post("/echo", json={"a": 1})

    assert response.json() == {"a": 1}
    assert len(response.headers["x-request-id"]) == 32
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert response.headers["cache-control"] == "no-store"


def test_a_good_caller_request_id_is_echoed_back(logged_app):
    client, _, _ = logged_app

    response = client.post("/echo", json={}, headers={"X-Request-ID": "caller-req-0001"})

    assert response.headers["x-request-id"] == "caller-req-0001"


def test_inputs_are_logged_with_secrets_redacted(logged_app):
    client, read_log, _ = logged_app

    client.post("/echo?mode=quick", json={"period": "1y", "password": "hunter2"})
    content = read_log()

    assert "INPUT POST /echo" in content
    assert '"period":"1y"' in content and '"mode":"quick"' in content
    assert "hunter2" not in content
    assert "RESPONSE POST /echo status=200" in content


def test_every_request_is_written_to_the_audit_database(logged_app):
    client, _, audit_store = logged_app

    response = client.post("/echo", json={"a": 1})
    row = audit_store.fetch_recent_records(1)[0]

    assert row["request_id"] == response.headers["x-request-id"]
    assert (row["http_method"], row["route_path"], row["status_code"]) == ("POST", "/echo", 200)
    assert json.loads(row["request_inputs"]) == {"body": {"a": 1}}


def test_a_body_over_the_limit_is_refused_with_413(logged_app):
    client, read_log, audit_store = logged_app

    response = client.post("/echo", json={"text": "x" * 500})

    assert response.status_code == 413
    assert response.json()["responseDetails"]["code"] == "REQUEST_TOO_LARGE"
    assert "rejected: body larger than 200 bytes" in read_log()
    assert audit_store.fetch_recent_records(1)[0]["status_code"] == 413


def test_an_unhandled_bug_still_answers_in_the_standard_format(logged_app):
    client, _, _ = logged_app

    response = client.get("/crash")
    body = response.json()

    assert response.status_code == 500
    assert body["success"] is False
    assert body["responseDetails"]["requestId"] == response.headers["x-request-id"]


def test_streaming_responses_are_not_cut_short(logged_app):
    client, _, _ = logged_app

    response = client.get("/stream")

    assert response.text == "one\ntwo\n"


def test_invalid_json_is_logged_as_unreadable_not_raised(logged_app):
    client, read_log, _ = logged_app

    response = client.post("/echo", content=b"{not json", headers={"Content-Type": "application/json"})

    assert response.status_code == 422
    assert "unreadable JSON" in read_log()
