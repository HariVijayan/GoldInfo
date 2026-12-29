"""
Application entry point.

Run from the Backend folder:

    python -m uvicorn main.app:app --reload

This module only wires things together: settings, logging, middleware,
exception handlers and routers. Behaviour lives in the layers it connects.
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from main.api.analysis.analysis_router import router as analysis_router
from main.api.forecast.forecast_router import router as forecast_router
from main.api.savings.savings_router import router as savings_router
from main.api.savings_monthly.savings_monthly_router import (
    router as savings_monthly_router,
)
from main.api.shared.system_router import router as system_router
from main.api.validation.request_validator import validate_request
from main.api.trend.trend_router import router as trend_router
from main.core.config.settings import Settings, get_settings
from main.core.errors.exception_handlers import register_exception_handlers
from main.core.logging.request_logging_middleware import RequestLoggingMiddleware
from main.core.logging.system_logging import (
    configure_system_logging,
    shutdown_system_logging,
)
from main.services.shared.market_data_maintenance import MarketDataMaintenance

logger = logging.getLogger("app.app")


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()

    log_file_path = configure_system_logging(settings)

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        logger.info(
            "%s %s started (system log: %s, settings file: %s, cors origins: %s)",
            settings.application_title,
            settings.application_version,
            log_file_path or "console only",
            settings.env_file_path or "none, using defaults",
            ", ".join(settings.allowed_cors_origins),
        )
        maintenance = MarketDataMaintenance(
            warmup_enabled=settings.market_warmup_enabled,
            cleanup_interval_seconds=settings.artifact_cleanup_interval_seconds,
        )
        maintenance.start()
        try:
            yield
        finally:
            maintenance.stop()
        logger.info("%s stopped", settings.application_title)
        shutdown_system_logging()

    application = FastAPI(
        title=settings.application_title,
        description=settings.application_description,
        version=settings.application_version,
        lifespan=lifespan,
    )

    # Added first so it sits inside the CORS layer: the responses it creates
    # itself (413, 500) then carry the CORS headers the browser needs.
    application.add_middleware(
        RequestLoggingMiddleware,
        maximum_request_body_bytes=settings.maximum_request_body_bytes,
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.allowed_cors_origins),
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type", "X-Request-ID"],
        expose_headers=["X-Request-ID"],
    )

    register_exception_handlers(application)

    for router in (
        system_router,
        analysis_router,
        trend_router,
        forecast_router,
        savings_router,
        savings_monthly_router,
    ):
        application.include_router(router, dependencies=[Depends(validate_request)])

    return application


app = create_app()
