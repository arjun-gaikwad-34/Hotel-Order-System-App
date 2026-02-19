"""API dependencies — dependency injection and exception handling.

Centralizes all FastAPI dependencies so endpoint handlers remain thin.
Uses FastAPI's Depends() for constructor injection of services.
"""

from __future__ import annotations

import logging
from typing import Annotated

from fastapi import Depends
from fastapi import HTTPException
from fastapi import Request
from fastapi import status
from fastapi.responses import JSONResponse

from backend.core.config import Settings
from backend.core.config import get_settings
from backend.domain.services.menu_service import MenuService
from backend.domain.services.order_service import OrderService
from backend.repository.base import DatabaseConnectionManager
from backend.repository.menu_repository import MenuRepository
from backend.repository.order_repository import OrderRepository

logger = logging.getLogger(__name__)


# ── Database Connection Manager ──


def get_db_manager(
    settings: Annotated[Settings, Depends(get_settings)],
) -> DatabaseConnectionManager:
    """Provide a DatabaseConnectionManager configured from settings.

    Args:
        settings: Application settings (injected).

    Returns:
        A configured DatabaseConnectionManager.
    """
    return DatabaseConnectionManager(settings.database_url)


# ── Repository Dependencies ──


def get_order_repository(
    db_manager: Annotated[DatabaseConnectionManager, Depends(get_db_manager)],
) -> OrderRepository:
    """Provide an OrderRepository.

    Args:
        db_manager: The database connection manager (injected).

    Returns:
        An OrderRepository instance.
    """
    return OrderRepository(db_manager)


def get_menu_repository(
    db_manager: Annotated[DatabaseConnectionManager, Depends(get_db_manager)],
) -> MenuRepository:
    """Provide a MenuRepository.

    Args:
        db_manager: The database connection manager (injected).

    Returns:
        A MenuRepository instance.
    """
    return MenuRepository(db_manager)


# ── Service Dependencies ──


def get_order_service(
    repository: Annotated[OrderRepository, Depends(get_order_repository)],
) -> OrderService:
    """Provide an OrderService with its repository dependency.

    Args:
        repository: The order repository (injected).

    Returns:
        An OrderService instance.
    """
    return OrderService(repository)


def get_menu_service(
    repository: Annotated[MenuRepository, Depends(get_menu_repository)],
) -> MenuService:
    """Provide a MenuService with its repository dependency.

    Args:
        repository: The menu repository (injected).

    Returns:
        A MenuService instance.
    """
    return MenuService(repository)


# ── Centralized Exception Handlers ──


async def http_exception_handler(
    request: Request,
    exc: HTTPException,
) -> JSONResponse:
    """Handle HTTP exceptions with consistent error structure.

    Args:
        request: The incoming request.
        exc: The HTTPException raised.

    Returns:
        A structured JSON error response.
    """
    logger.warning(
        "HTTP %d: %s | path=%s",
        exc.status_code,
        exc.detail,
        request.url.path,
    )
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.status_code,
                "message": exc.detail,
                "path": request.url.path,
            },
        },
    )


async def generic_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    """Handle unhandled exceptions without leaking internals.

    Logs the full exception for debugging but returns a safe message.
    This prevents OWASP A09:2021 (Security Logging and Monitoring Failures).

    Args:
        request: The incoming request.
        exc: The unhandled exception.

    Returns:
        A generic 500 error response.
    """
    logger.exception(
        "Unhandled exception on %s %s",
        request.method,
        request.url.path,
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": {
                "code": 500,
                "message": "An internal error occurred. Please try again later.",
                "path": request.url.path,
            },
        },
    )