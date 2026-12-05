import json

from main.core.logging.request_context import reset_current_request_id, set_current_request_id
from main.core.responses.api_response import (
    ErrorDetail,
    build_error_json_response,
    build_error_response,
    build_success_json_response,
    build_success_response,
    empty_run_metadata,
)


def test_success_response_has_the_standard_shape():
    body = build_success_response("Done.", {"value": 1}, code="DONE")

    assert body["success"] is True
    assert body["errors"] == []
    assert body["otherData"] == {"value": 1}
    assert set(body["responseDetails"]) == {"message", "code", "requestId", "timestamp"}
    assert body["responseDetails"]["code"] == "DONE"


def test_success_without_data_has_an_empty_object():
    assert build_success_response("Done.")["otherData"] == {}


def test_error_response_defaults_to_one_error_and_empty_metadata():
    body = build_error_response("It failed.", "FAILED")

    assert body["success"] is False
    assert body["errors"] == [{"code": "FAILED", "message": "It failed."}]
    assert body["otherData"] == {"metadata": empty_run_metadata()}


def test_error_detail_includes_the_field_only_when_given():
    assert ErrorDetail("C", "m").to_dict() == {"code": "C", "message": "m"}
    assert ErrorDetail("C", "m", "period").to_dict()["field"] == "period"


def test_every_response_carries_the_current_request_id():
    token = set_current_request_id("request-abc-123")
    try:
        body = build_success_response("Done.")
    finally:
        reset_current_request_id(token)

    assert body["responseDetails"]["requestId"] == "request-abc-123"


def test_json_responses_set_status_codes_and_encode_content():
    success = build_success_json_response("Done.", {"n": 1}, status_code=201)
    failure = build_error_json_response(503, "Down.", "DOWN")

    assert success.status_code == 201
    assert json.loads(success.body)["otherData"] == {"n": 1}
    assert failure.status_code == 503
    assert json.loads(failure.body)["responseDetails"]["code"] == "DOWN"
