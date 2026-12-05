import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel

from main.core.errors.application_errors import ForecastError, InputValidationError
from main.core.errors.exception_handlers import (
    describe_exception,
    register_exception_handlers,
)


class Payload(BaseModel):
    amount: int


@pytest.fixture
def client():
    application = FastAPI()
    register_exception_handlers(application)

    @application.get("/application-error")
    def raise_application_error():
        error = ForecastError("The forecast failed.", 502)
        error.run_metadata = {"file_count": 1, "files": [{"filename": "a.csv"}]}
        raise error

    @application.get("/field-error")
    def raise_field_error():
        raise InputValidationError("amount is too big", field="amount")

    @application.get("/bug")
    def raise_bug():
        raise RuntimeError("secret internal detail")

    @application.post("/body")
    def read_body(payload: Payload):
        return payload.model_dump()

    return TestClient(application, raise_server_exceptions=False)


def test_application_error_uses_its_own_status_message_and_metadata(client):
    response = client.get("/application-error")
    body = response.json()

    assert response.status_code == 502
    assert body["success"] is False
    assert body["responseDetails"]["code"] == "FORECAST_FAILED"
    assert body["errors"][0]["message"] == "The forecast failed."
    assert body["otherData"]["metadata"]["file_count"] == 1


def test_error_names_the_field_to_blame(client):
    body = client.get("/field-error").json()

    assert body["errors"][0]["field"] == "amount"


def test_unexpected_exception_never_leaks_its_message(client):
    response = client.get("/bug")
    body = response.json()

    assert response.status_code == 500
    assert body["responseDetails"]["code"] == "INTERNAL_SERVER_ERROR"
    assert "secret internal detail" not in response.text
    assert "Quote reference" in body["responseDetails"]["message"]


def test_validation_error_lists_each_invalid_field(client):
    response = client.post("/body", json={"amount": "not a number"})
    body = response.json()

    assert response.status_code == 422
    assert body["responseDetails"]["code"] == "REQUEST_VALIDATION_FAILED"
    assert body["errors"][0]["field"] == "amount"
    assert body["responseDetails"]["message"].startswith("Invalid request. amount:")


def test_unknown_route_and_wrong_method_use_the_same_shape(client):
    not_found = client.get("/missing")
    wrong_method = client.post("/application-error")

    assert (not_found.status_code, not_found.json()["errors"][0]["code"]) == (404, "NOT_FOUND")
    assert wrong_method.status_code == 405
    assert wrong_method.json()["success"] is False


def test_describe_exception_returns_status_and_body_for_both_kinds():
    known_status, known_body = describe_exception(ForecastError("known", 502))
    unknown_status, unknown_body = describe_exception(ValueError("bug"))

    assert known_status == 502 and known_body["errors"][0]["message"] == "known"
    assert unknown_status == 500 and unknown_body["success"] is False
