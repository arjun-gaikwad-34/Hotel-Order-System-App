"""Menu service — business logic for menu item management.

The service layer for menu operations. Orchestrates business rules
and delegates persistence to the MenuRepository.
"""

from __future__ import annotations

import logging
from typing import Optional

from backend.domain.models.menu_item import MenuItem
from backend.repository.menu_repository import MenuRepository

logger = logging.getLogger(__name__)


class MenuItemNotFoundError(Exception):
    """Raised when a menu item cannot be found by ID."""

    def __init__(self, item_id: int) -> None:
        self.item_id = item_id
        super().__init__(f"Menu item with ID {item_id} not found.")


class MenuService:
    """Business logic for menu item management.

    Args:
        repository: The menu repository for data access.
    """

    def __init__(self, repository: MenuRepository) -> None:
        self._repository = repository

    def get_all_items(self) -> list[MenuItem]:
        """Retrieve all menu items.

        Returns:
            A list of all MenuItem domain objects.
        """
        logger.info("Fetching all menu items")
        items = self._repository.get_all()
        logger.info("Retrieved %d menu items", len(items))
        return items

    def get_item_by_id(self, item_id: int) -> MenuItem:
        """Retrieve a single menu item by ID.

        Args:
            item_id: The unique menu item identifier.

        Returns:
            The MenuItem domain object.

        Raises:
            MenuItemNotFoundError: If no item exists with the given ID.
        """
        logger.info("Fetching menu item with ID %d", item_id)
        item = self._repository.get_by_id(item_id)
        if item is None:
            logger.warning("Menu item with ID %d not found", item_id)
            raise MenuItemNotFoundError(item_id)
        return item

    def create_item(
        self,
        name: str,
        price: float,
        description: str = "",
    ) -> MenuItem:
        """Create a new menu item.

        Args:
            name: Display name.
            price: Item price.
            description: Optional description.

        Returns:
            The created MenuItem with its assigned ID.

        Raises:
            ValueError: If business validation fails.
        """
        logger.info("Creating menu item '%s' at price %.2f", name, price)

        # Domain model constructor enforces business rules
        item = MenuItem(
            name=name,
            price=price,
            description=description,
        )

        created = self._repository.create(item)
        logger.info("Menu item created with ID %d", created.id)
        return created

    def update_item(
        self,
        item_id: int,
        name: Optional[str] = None,
        price: Optional[float] = None,
        description: Optional[str] = None,
    ) -> MenuItem:
        """Update an existing menu item.

        Only provided (non-None) fields are updated.

        Args:
            item_id: The unique menu item identifier.
            name: New name (optional).
            price: New price (optional).
            description: New description (optional).

        Returns:
            The updated MenuItem.

        Raises:
            MenuItemNotFoundError: If the item does not exist.
            ValueError: If validation fails on updated fields.
        """
        logger.info("Updating menu item %d", item_id)

        existing = self._repository.get_by_id(item_id)
        if existing is None:
            raise MenuItemNotFoundError(item_id)

        # Apply updates to a new domain model (validates business rules)
        updated_item = MenuItem(
            id=item_id,
            name=name if name is not None else existing.name,
            price=price if price is not None else existing.price,
            description=(
                description if description is not None else existing.description
            ),
        )

        result = self._repository.update(updated_item)
        if result is None:
            raise MenuItemNotFoundError(item_id)

        logger.info("Menu item %d updated", item_id)
        return result

    def delete_item(self, item_id: int) -> bool:
        """Delete a menu item by ID.

        Args:
            item_id: The unique menu item identifier.

        Returns:
            True if deleted.

        Raises:
            MenuItemNotFoundError: If the item does not exist.
        """
        logger.info("Deleting menu item %d", item_id)
        deleted = self._repository.delete(item_id)
        if not deleted:
            raise MenuItemNotFoundError(item_id)
        logger.info("Menu item %d deleted", item_id)
        return True
