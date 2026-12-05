import pytest

from main.core.errors import application_errors as errors


def test_message_status_and_code_have_defaults_per_class():
    error = errors.InputValidationError("bad value", field="period")

    assert error.message == "bad value"
    assert str(error) == "bad value"
    assert error.http_status_code == 422
    assert error.error_code == "INPUT_VALIDATION_FAILED"
    assert error.field == "period"
    assert error.run_metadata is None


def test_status_and_code_can_be_overridden_per_instance():
    error = errors.ForecastError("too few rows", 500, error_code="CUSTOM")

    assert error.http_status_code == 500
    assert error.error_code == "CUSTOM"


@pytest.mark.parametrize(
    ("error_class", "status_code", "error_code"),
    [
        (errors.MarketDataUnavailableError, 502, "MARKET_DATA_UNAVAILABLE"),
        (errors.DataProcessingError, 500, "DATA_PROCESSING_FAILED"),
        (errors.AnalysisError, 502, "ANALYSIS_FAILED"),
        (errors.ForecastError, 502, "FORECAST_FAILED"),
        (errors.SavingsError, 502, "SAVINGS_COMPARISON_FAILED"),
        (errors.ModelPipelineError, 502, "MODEL_REQUEST_FAILED"),
        (errors.UnknownModelError, 422, "MODEL_NOT_FOUND"),
        (errors.ModelProviderUnavailableError, 503, "MODEL_PROVIDER_UNAVAILABLE"),
        (errors.InvalidModelResponseError, 502, "MODEL_RESPONSE_INVALID"),
    ],
)
def test_every_error_has_a_stable_status_and_code(error_class, status_code, error_code):
    error = error_class("message")

    assert isinstance(error, errors.ApplicationError)
    assert (error.http_status_code, error.error_code) == (status_code, error_code)


def test_model_errors_share_one_base_class():
    for error_class in (
        errors.UnknownModelError,
        errors.ModelProviderUnavailableError,
        errors.InvalidModelResponseError,
    ):
        assert issubclass(error_class, errors.ModelPipelineError)
