"""Order repository — data access for orders.

Encapsulates all SQL queries for the orders table.
Returns domain models, never raw dicts or sqlite3.Row objects.
"""

from __future__ import annotations

from typing import Optional

from backend.domain.models.order import Order
from backend.domain.models.order import OrderStatus
from backend.repository.base import BaseRepository


class OrderRepository(BaseRepository):
    """Data access layer for Order entities.

    All methods return domain model instances, never raw database types.
    SQL is parameterized to prevent injection (OWASP A03:2021).
    """

    def get_all(self) -> list[Order]:
        """Retrieve all orders from the database.

        Returns:
            A list of Order domain objects, ordered by ID descending.
        """
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                "SELECT id, guest_name, items, status "
                "FROM orders ORDER BY id DESC",
            )
            rows = cursor.fetchall()
            return [self._row_to_order(row) for row in rows]
        finally:
            conn.close()

    def get_by_id(self, order_id: int) -> Optional[Order]:
        """Retrieve a single order by its ID.

        Args:
            order_id: The unique order identifier.

        Returns:
            The Order if found, None otherwise.
        """
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                "SELECT id, guest_name, items, status "
                "FROM orders WHERE id = ?",
                (order_id,),
            )
            row = cursor.fetchone()
            if row is None:
                return None
            return self._row_to_order(row)
        finally:
            conn.close()

    def create(self, order: Order) -> Order:
        """Persist a new order to the database.

        Args:
            order: The Order domain object to persist.

        Returns:
            The Order with its newly assigned ID.
        """
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                "INSERT INTO orders (guest_name, items, status) "
                "VALUES (?, ?, ?)",
                (
                    order.guest_name,
                    ",".join(order.items),
                    order.status.value,
                ),
            )
            conn.commit()
            order.id = cursor.lastrowid
            return order
        finally:
            conn.close()

    def update_status(
        self,
        order_id: int,
        status: OrderStatus,
    ) -> Optional[Order]:
        """Update the status of an existing order.

        Args:
            order_id: The unique order identifier.
            status: The new OrderStatus to set.

        Returns:
            The updated Order if found, None otherwise.
        """
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                "UPDATE orders SET status = ? WHERE id = ?",
                (status.value, order_id),
            )
            conn.commit()
            if cursor.rowcount == 0:
                return None
            return self.get_by_id(order_id)
        finally:
            conn.close()

    def delete(self, order_id: int) -> bool:
        """Delete an order by its ID.

        Args:
            order_id: The unique order identifier.

        Returns:
            True if the order was deleted, False if not found.
        """
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                "DELETE FROM orders WHERE id = ?",
                (order_id,),
            )
            conn.commit()
            return cursor.rowcount > 0
        finally:
            conn.close()

    @staticmethod
    def _row_to_order(row: object) -> Order:
        """Map a database row to an Order domain model.

        This is the ONLY place where database column names are known.
        If the schema changes, only this method needs to update.

        Args:
            row: A sqlite3.Row object.

        Returns:
            An Order domain model instance.
        """
        # sqlite3.Row supports index access
        row_dict = dict(row)  # type: ignore[arg-type]
        items_raw: str = row_dict["items"]
        items = [
            item.strip()
            for item in items_raw.split(",")
            if item.strip()
        ]

        return Order(
            id=row_dict["id"],
            guest_name=row_dict["guest_name"],
            items=items,
            status=OrderStatus.from_string(row_dict["status"]),
        )