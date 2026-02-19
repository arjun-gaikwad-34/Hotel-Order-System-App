"""MenuItem test data factory.

Produces valid MenuItem domain objects with sensible defaults.
All values are deterministic.

Usage:
    item = MenuItemFactory.create()
    item = MenuItemFactory.create(price=19.99)
    items = MenuItemFactory.create_batch(3)
"""

from __future__ import annotations

from backend.domain.models.menu_item import MenuItem


class MenuItemFactory:
    """Factory for creating MenuItem test fixtures."""

    _counter: int = 0

    # Deterministic menu items for variety without randomness
    _SAMPLE_ITEMS: list[tuple[str, float]] = [
        ("Burger", 9.99),
        ("Fries", 4.99),
        ("Pasta", 12.50),
        ("Salad", 7.99),
        ("Steak", 24.99),
        ("Soup", 5.99),
        ("Pizza", 14.99),
        ("Sandwich", 8.49),
    ]

    @classmethod
    def create(
        cls,
        *,
        id: int | None = None,
        name: str | None = None,
        price: float | None = None,
        description: str = "",
    ) -> MenuItem:
        """Create a single valid MenuItem with deterministic defaults.

        Args:
            id: Optional item ID (auto-incremented if None).
            name: Item name (default: cycles through sample items).
            price: Item price (default: from sample items).
            description: Item description.

        Returns:
            A valid MenuItem domain object.
        """
        cls._counter += 1
        sample_idx = (cls._counter - 1) % len(cls._SAMPLE_ITEMS)
        sample_name, sample_price = cls._SAMPLE_ITEMS[sample_idx]

        return MenuItem(
            id=id if id is not None else cls._counter,
            name=name or sample_name,
            price=price if price is not None else sample_price,
            description=description,
        )

    @classmethod
    def create_batch(cls, count: int, **kwargs: object) -> list[MenuItem]:
        """Create multiple MenuItems with sequential data.

        Args:
            count: Number of items to create.
            **kwargs: Overrides passed to each create() call.

        Returns:
            A list of MenuItem domain objects.
        """
        return [cls.create(**kwargs) for _ in range(count)]  # type: ignore[arg-type]

    @classmethod
    def reset(cls) -> None:
        """Reset the counter for test isolation."""
        cls._counter = 0
