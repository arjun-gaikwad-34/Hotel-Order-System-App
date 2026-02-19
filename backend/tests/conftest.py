"""Shared test fixtures — database, clients, and dependency overrides.

This conftest.py provides:
  - In-memory SQLite database (no file I/O, fully isolated)
  - Schema creation/teardown per test
  - FastAPI TestClient with overridden dependencies
  - Factory access via fixtures

Every test starts with a clean database. Tests are order-independent.
"""

from __future__ import annotations

import sqlite3
from collections.abc import Generator
from typing import Any

import pytest
from fastapi.testclient import TestClient

from backend.api.v1.dependencies import get_db_manager
from backend.main import create_app
from backend.repository.base import DatabaseConnectionManager


# ── Database Schema ──

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS menu (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    price REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    guest_name TEXT NOT NULL,
    items TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Pending'
);
"""


# ── Fixtures ──


@pytest.fixture()
def db_connection() -> Generator[sqlite3.Connection, None, None]:
    """Provide a fresh in-memory SQLite connection with schema applied.

    Yields:
        A sqlite3.Connection to an in-memory database.
    """
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA_SQL)
    yield conn
    conn.close()


@pytest.fixture()
def db_manager(db_connection: sqlite3.Connection) -> DatabaseConnectionManager:
    """Provide a DatabaseConnectionManager backed by in-memory SQLite.

    This overrides the production database with an isolated test database.

    Args:
        db_connection: The in-memory connection fixture.

    Returns:
        A DatabaseConnectionManager using ':memory:'.
    """

    class InMemoryConnectionManager(DatabaseConnectionManager):
        """Test-only connection manager that reuses a single connection.

        This ensures all operations within a test share the same
        in-memory database (SQLite in-memory DBs are connection-scoped).
        """

        def __init__(self, connection: sqlite3.Connection) -> None:
            super().__init__(":memory:")
            self._shared_connection = connection

        def get_connection(self) -> sqlite3.Connection:
            """Return the shared in-memory connection."""
            return self._shared_connection

    return InMemoryConnectionManager(db_connection)


@pytest.fixture()
def app(db_manager: DatabaseConnectionManager) -> Any:
    """Provide a FastAPI app with test dependencies.

    Overrides the database dependency to use in-memory SQLite.

    Args:
        db_manager: The test database manager.

    Returns:
        A configured FastAPI application.
    """
    test_app = create_app()

    # Override the DB manager dependency for all routes
    test_app.dependency_overrides[get_db_manager] = lambda: db_manager

    return test_app


@pytest.fixture()
def client(app: Any) -> Generator[TestClient, None, None]:
    """Provide a TestClient for the FastAPI app.

    Args:
        app: The test FastAPI application.

    Yields:
        A TestClient instance.
    """
    with TestClient(app) as test_client:
        yield test_client
