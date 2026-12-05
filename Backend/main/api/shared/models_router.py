"""The AI models installed locally, for the header model picker."""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from main.api.api_routes import ROUTE_MODELS
from main.core.llm.pipelines.registry import list_available_models
from main.core.responses.api_response import build_success_json_response

router = APIRouter(tags=["models"])


@router.get(ROUTE_MODELS)
def list_models() -> JSONResponse:
    catalog = list_available_models()
    return build_success_json_response(
        message=f"{len(catalog.models)} model(s) listed.",
        code="MODELS_LISTED",
        other_data=catalog.to_dict(),
    )
