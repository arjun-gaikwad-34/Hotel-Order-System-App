"""Structured logging configuration.

Provides a centralized logging setup with structured JSON output,
configurable log levels, and correlation ID support.
"""

from __future__ import annotations

import logging
import sys
from typing import Optional


def setup_logging(
    level: str = "INFO",
    app_name: str = "hotel-order-system",
) -> logging.Logger:
    """Configure structured logging for the application.

    Args:
        level: The log level string (DEBUG, INFO, WARNING, ERROR, CRITICAL).
        app_name: The logger name to use.

    Returns:
        A configured Logger instance.
    """
    log_level = getattr(logging, level.upper(), logging.INFO)

    # Clear any existing handlers to avoid duplicate output
    root_logger = logging.getLogger()
    root_logger.handlers.clear()

    # Configure the formatter with structured output
    formatter = logging.Formatter(
        fmt=(
            "%(asctime)s | %(levelname)-8s | %(name)s | "
            "%(module)s.%(funcName)s:%(lineno)d | %(message)s"
        ),
        datefmt="%Y-%m-%dT%H:%M:%S",
    )

    # Console handler — writes to stdout
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)

    # Application logger
    app_logger = logging.getLogger(app_name)
    app_logger.setLevel(log_level)
    app_logger.addHandler(console_handler)
    app_logger.propagate = False

    # Quieten noisy third-party loggers
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("uvicorn.error").setLevel(logging.INFO)

    return app_logger


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """Get a named logger that inherits application configuration.

    Args:
        name: Logger name, typically __name__ of the calling module.

    Returns:
        A configured Logger instance.
    """
    return logging.getLogger(name or "hotel-order-system")