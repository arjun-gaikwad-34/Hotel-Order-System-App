"""Hotel Order System — Application entry point.

This module creates and configures the FastAPI application using the
layered architecture defined in Track 1. All business logic, data access,
and serialization live in their respective layers.

main.py is responsible ONLY for:
  - Creating the FastAPI app instance
  - Registering routers
  - Registering exception handlers
  - Configuring middleware (CORS, logging)
  - Running the server (via uvicorn)
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi import HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.api.v1.dependencies import generic_exception_handler
from backend.api.v1.dependencies import http_exception_handler
from backend.api.v1.endpoints.menu import router as menu_router
from backend.api.v1.endpoints.orders import router as orders_router
from backend.core.config import get_settings
from backend.core.logging import setup_logging


def create_app() -> FastAPI:
    """Application factory — creates and configures the FastAPI instance.

    This pattern enables:
      - Multiple app configurations (dev, test, prod)
      - Clean test setup via overriding dependencies
      - Separation of app creation from server startup

    Returns:
        A fully configured FastAPI application.
    """
    settings = get_settings()

    # Set up structured logging
    setup_logging(level=settings.log_level, app_name="hotel-order-system")

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="Enterprise-grade Hotel Order System API",
        docs_url="/docs" if not settings.is_production else None,
        redoc_url="/redoc" if not settings.is_production else None,
    )

    # ── CORS Middleware ──
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Exception Handlers ──
    app.add_exception_handler(HTTPException, http_exception_handler)  # type: ignore[arg-type]
    app.add_exception_handler(Exception, generic_exception_handler)  # type: ignore[arg-type]

    # ── API Routers (v1) ──
    app.include_router(orders_router, prefix="/api/v1")
    app.include_router(menu_router, prefix="/api/v1")

    # ── Health Check ──
    @app.get("/health", tags=["System"])
    def health_check() -> dict[str, str]:
        """Simple health check for load balancers and monitoring."""
        return {"status": "healthy", "version": settings.app_version}

    return app


# Create the application instance
app = create_app()