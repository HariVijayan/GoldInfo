import json
import logging

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from fastapi.testclient import TestClient
import pytest

from main.core.config.settings import load_settings
from main.core.errors.exception_handlers import register_exception_handlers
from main.core.logging.request_logging_middleware import (
    MAXIMUM_LIST_ITEMS,
    MAXIMUM_STRING_CHARACTERS,
    REDACTED_TEXT,
    RequestLoggingMiddleware,
    format_for_logging,
    is_sensitive_key,
    sanitize_for_logging,
)
from main.core.logging.system_logging import ROOT_LOGGER_NAME, configure_system_logging


@pytest.fixture
def logged_app(tmp_path):
    settings = load_settings()
    log_path = configure_system_logging(settings)

    application = FastAPI()
    application.add_middleware(
        RequestLoggingMiddleware, maximum_request_body_bytes=200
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

    return TestClient(application, raise_server_exceptions=False), read_log


def test_every_response_gets_a_request_id_and_security_headers(logged_app):
    client, _ = logged_app
    response = client.post("/echo", json={"a": 1})

    assert response.json() == {"a": 1}
    assert len(response.headers["x-request-id"]) == 32
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert response.headers["cache-control"] == "no-store"


def test_a_good_caller_request_id_is_echoed_back(logged_app):
    client, _ = logged_app

    response = client.post("/echo", json={}, headers={"X-Request-ID": "caller-req-0001"})

    assert response.headers["x-request-id"] == "caller-req-0001"


def test_inputs_are_logged_with_secrets_redacted(logged_app):
    client, read_log = logged_app

    client.post("/echo?mode=quick", json={"period": "1y", "password": "hunter2"})
    content = read_log()

    assert "INPUT POST /echo" in content
    assert '"period":"1y"' in content and '"mode":"quick"' in content
    assert "hunter2" not in content
    assert "RESPONSE POST /echo status=200" in content


def test_a_body_over_the_limit_is_refused_with_413(logged_app):
    client, read_log = logged_app

    response = client.post("/echo", json={"text": "x" * 500})

    assert response.status_code == 413
    assert response.json()["responseDetails"]["code"] == "REQUEST_TOO_LARGE"
    assert "rejected: body larger than 200 bytes" in read_log()
    assert "RESPONSE POST /echo status=413" in read_log()


def test_an_unhandled_bug_still_answers_in_the_standard_format(logged_app):
    client, _ = logged_app

    response = client.get("/crash")
    body = response.json()

    assert response.status_code == 500
    assert body["success"] is False
    assert body["responseDetails"]["requestId"] == response.headers["x-request-id"]


def test_streaming_responses_are_not_cut_short(logged_app):
    client, _ = logged_app

    response = client.get("/stream")

    assert response.text == "one\ntwo\n"


def test_invalid_json_is_logged_as_unreadable_not_raised(logged_app):
    client, read_log = logged_app

    response = client.post("/echo", content=b"{not json", headers={"Content-Type": "application/json"})

    assert response.status_code == 422
    assert "unreadable JSON" in read_log()


def test_sensitive_keys_are_recognised_in_any_case():
    assert is_sensitive_key("Password")
    assert is_sensitive_key("user_api_key")
    assert not is_sensitive_key("retail_charge_pct")


def test_secret_values_are_redacted_at_any_depth():
    sanitized = sanitize_for_logging({"a": {"authToken": "x", "keep": 1}, "password": "p"})

    assert sanitized == {"a": {"authToken": REDACTED_TEXT, "keep": 1}, "password": REDACTED_TEXT}


def test_long_strings_and_lists_are_shortened():
    sanitized = sanitize_for_logging({"text": "x" * 2000, "items": list(range(500))})

    assert len(sanitized["text"]) < MAXIMUM_STRING_CHARACTERS + 50
    assert "2000 characters" in sanitized["text"]
    assert len(sanitized["items"]) == MAXIMUM_LIST_ITEMS + 1
    assert sanitized["items"][-1].startswith("...(")


def test_odd_values_become_text_and_deep_nesting_is_cut():
    class Odd:
        def __str__(self):
            return "odd-value"

    nested: dict = {}
    cursor = nested
    for _ in range(12):
        cursor["next"] = {}
        cursor = cursor["next"]

    assert sanitize_for_logging(Odd()) == "odd-value"
    assert "nested too deeply" in json.dumps(sanitize_for_logging(nested))
    assert sanitize_for_logging(None) is None and sanitize_for_logging(2.5) == 2.5


def test_format_for_logging_is_compact_json():
    assert format_for_logging({"a": 1, "b": [1, 2]}) == '{"a":1,"b":[1,2]}'
    assert format_for_logging({"token": "t"}) == f'{{"token":"{REDACTED_TEXT}"}}'
