"""Health check: is the server up."""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from main.api.api_routes import ROUTE_HEALTH
from main.core.config.settings import get_settings
from main.core.responses.api_response import build_success_json_response

router = APIRouter(tags=["health"])


@router.get(ROUTE_HEALTH)
def health_check() -> JSONResponse:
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
