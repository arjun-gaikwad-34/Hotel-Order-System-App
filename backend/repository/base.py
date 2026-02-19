"""Base repository — database connection management.

Provides a centralized, testable database connection factory.
Repositories inherit from BaseRepository to get connection management.
The connection source is injectable for testing (in-memory SQLite).
"""

from __future__ import annotations

import sqlite3
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Generator


class DatabaseConnectionManager:
    """Manages SQLite database connections.

    Attributes:
        db_path: Path to the SQLite database file.

    Example:
        >>> manager = DatabaseConnectionManager(":memory:")
        >>> with manager.connect() as conn:
        ...     cursor = conn.execute("SELECT 1")
    """

    def __init__(self, db_path: str) -> None:
        self._db_path = db_path

    @property
    def db_path(self) -> str:
        """The configured database path."""
        return self._db_path

    def get_connection(self) -> sqlite3.Connection:
        """Create and return a new database connection.

        Returns:
            A configured sqlite3.Connection with Row factory.
        """
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def connect(self) -> Generator[sqlite3.Connection, None, None]:
        """Context-manager–style generator for connections.

        Yields:
            A sqlite3.Connection that is closed after use.
        """
        conn = self.get_connection()
        try:
            yield conn
        finally:
            conn.close()


class BaseRepository:
    """Base class for all repositories.

    Provides shared database connection management.
    Subclasses implement domain-specific data access methods.

    Args:
        db_manager: The database connection manager to use.
    """

    def __init__(self, db_manager: DatabaseConnectionManager) -> None:
        self._db_manager = db_manager

    def _get_connection(self) -> sqlite3.Connection:
        """Get a database connection from the manager.

        Returns:
            A configured sqlite3.Connection.
        """
        return self._db_manager.get_connection()