"""Menu repository — data access for menu items.

Encapsulates all SQL queries for the menu table.
Returns domain models, never raw dicts or sqlite3.Row objects.
"""

from __future__ import annotations

from typing import Optional

from backend.domain.models.menu_item import MenuItem
from backend.repository.base import BaseRepository


class MenuRepository(BaseRepository):
    """Data access layer for MenuItem entities.

    All methods return domain model instances, never raw database types.
    SQL is parameterized to prevent injection (OWASP A03:2021).
    """

    def get_all(self) -> list[MenuItem]:
        """Retrieve all menu items from the database.

        Returns:
            A list of MenuItem domain objects, ordered by name.
        """
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                "SELECT id, name, price, "
                "COALESCE(description, '') as description "
                "FROM menu ORDER BY name",
            )
            rows = cursor.fetchall()
            return [self._row_to_menu_item(row) for row in rows]
        finally:
            conn.close()

    def get_by_id(self, item_id: int) -> Optional[MenuItem]:
        """Retrieve a single menu item by its ID.

        Args:
            item_id: The unique menu item identifier.

        Returns:
            The MenuItem if found, None otherwise.
        """
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                "SELECT id, name, price, "
                "COALESCE(description, '') as description "
                "FROM menu WHERE id = ?",
                (item_id,),
            )
            row = cursor.fetchone()
            if row is None:
                return None
            return self._row_to_menu_item(row)
        finally:
            conn.close()

    def create(self, item: MenuItem) -> MenuItem:
        """Persist a new menu item to the database.

        Args:
            item: The MenuItem domain object to persist.

        Returns:
            The MenuItem with its newly assigned ID.
        """
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                "INSERT INTO menu (name, price) VALUES (?, ?)",
                (item.name, item.price),
            )
            conn.commit()
            item.id = cursor.lastrowid
            return item
        finally:
            conn.close()

    def update(self, item: MenuItem) -> Optional[MenuItem]:
        """Update an existing menu item.

        Args:
            item: The MenuItem with updated fields. Must have an ID.

        Returns:
            The updated MenuItem if found, None otherwise.

        Raises:
            ValueError: If the MenuItem has no ID.
        """
        if item.id is None:
            msg = "Cannot update a MenuItem without an ID."
            raise ValueError(msg)

        conn = self._get_connection()
        try:
            cursor = conn.execute(
                "UPDATE menu SET name = ?, price = ? WHERE id = ?",
                (item.name, item.price, item.id),
            )
            conn.commit()
            if cursor.rowcount == 0:
                return None
            return self.get_by_id(item.id)
        finally:
            conn.close()

    def delete(self, item_id: int) -> bool:
        """Delete a menu item by its ID.

        Args:
            item_id: The unique menu item identifier.

        Returns:
            True if the item was deleted, False if not found.
        """
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                "DELETE FROM menu WHERE id = ?",
                (item_id,),
            )
            conn.commit()
            return cursor.rowcount > 0
        finally:
            conn.close()

    @staticmethod
    def _row_to_menu_item(row: object) -> MenuItem:
        """Map a database row to a MenuItem domain model.

        Args:
            row: A sqlite3.Row object.

        Returns:
            A MenuItem domain model instance.
        """
        row_dict = dict(row)  # type: ignore[arg-type]
        return MenuItem(
            id=row_dict["id"],
            name=row_dict["name"],
            price=float(row_dict["price"]),
            description=row_dict.get("description", ""),
        )
