"""System endpoints: is the server up, and which AI models are installed locally.
"""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from main.api.api_routes import ROUTE_HEALTH, ROUTE_MODELS
from main.core.config.settings import get_settings
from main.core.llm.model_pipelines import list_available_models
from main.core.responses.api_response import build_success_json_response


router = APIRouter(tags=["system"])


@router.get(ROUTE_HEALTH)
def health_check() -> JSONResponse:
    """Report that the server is up, for monitoring and container health checks."""
    settings = get_settings()
    return build_success_json_response(
        message="The server is running.",
        code="HEALTH_OK",
        other_data={
            "status": "ok",
            "service": settings.application_title,
            "version": settings.application_version,
        },
    )


@router.get(ROUTE_MODELS)
def list_models() -> JSONResponse:
    """List the installed AI models and whether the AI Overview is enabled."""
    catalog = list_available_models()
    return build_success_json_response(
        message=f"{len(catalog.models)} model(s) listed.",
        code="MODELS_LISTED",
        other_data=catalog.to_dict(),
    )
