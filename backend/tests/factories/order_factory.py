"""Order test data factory.

Produces valid Order domain objects with sensible defaults.
All values are deterministic — no randomness, no UUIDs, no timestamps.

Usage:
    order = OrderFactory.create()
    order = OrderFactory.create(status=OrderStatus.COMPLETED)
    orders = OrderFactory.create_batch(5)
"""

from __future__ import annotations

from backend.domain.models.order import Order
from backend.domain.models.order import OrderStatus


class OrderFactory:
    """Factory for creating Order test fixtures."""

    _counter: int = 0

    @classmethod
    def create(
        cls,
        *,
        id: int | None = None,
        guest_name: str | None = None,
        items: list[str] | None = None,
        status: OrderStatus = OrderStatus.PENDING,
    ) -> Order:
        """Create a single valid Order with deterministic defaults.

        Args:
            id: Optional order ID (auto-incremented if None).
            guest_name: Guest name (default: "Guest N").
            items: Order items (default: ["Burger", "Fries"]).
            status: Order status (default: PENDING).

        Returns:
            A valid Order domain object.
        """
        cls._counter += 1
        return Order(
            id=id if id is not None else cls._counter,
            guest_name=guest_name or f"Guest {cls._counter}",
            items=items or ["Burger", "Fries"],
            status=status,
        )

    @classmethod
    def create_batch(cls, count: int, **kwargs: object) -> list[Order]:
        """Create multiple Orders with sequential data.

        Args:
            count: Number of orders to create.
            **kwargs: Overrides passed to each create() call.

        Returns:
            A list of Order domain objects.
        """
        return [cls.create(**kwargs) for _ in range(count)]  # type: ignore[arg-type]

    @classmethod
    def reset(cls) -> None:
        """Reset the counter for test isolation."""
        cls._counter = 0
