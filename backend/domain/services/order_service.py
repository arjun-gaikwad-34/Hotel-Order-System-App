"""Order service — business logic orchestration.

The service layer:
  - Receives DTOs from the API layer
  - Maps DTOs to domain models
  - Applies business rules
  - Delegates persistence to the repository
  - Maps domain models back to DTOs for the response

The service never knows about HTTP, FastAPI, or database internals.
"""

from __future__ import annotations

import logging
from typing import Optional

from backend.domain.models.order import Order
from backend.domain.models.order import OrderStatus
from backend.repository.order_repository import OrderRepository

logger = logging.getLogger(__name__)


class OrderNotFoundError(Exception):
    """Raised when an order cannot be found by ID."""

    def __init__(self, order_id: int) -> None:
        self.order_id = order_id
        super().__init__(f"Order with ID {order_id} not found.")


class InvalidStatusTransitionError(Exception):
    """Raised when an order status transition is not allowed."""

    def __init__(self, order_id: int, current: str, target: str) -> None:
        self.order_id = order_id
        self.current_status = current
        self.target_status = target
        super().__init__(
            f"Cannot transition order {order_id} "
            f"from '{current}' to '{target}'.",
        )


class OrderService:
    """Business logic for order management.

    This service orchestrates order operations, enforces business rules,
    and delegates data access to the OrderRepository.

    Args:
        repository: The order repository for data access.
    """

    def __init__(self, repository: OrderRepository) -> None:
        self._repository = repository

    def get_all_orders(self) -> list[Order]:
        """Retrieve all orders.

        Returns:
            A list of all Order domain objects.
        """
        logger.info("Fetching all orders")
        orders = self._repository.get_all()
        logger.info("Retrieved %d orders", len(orders))
        return orders

    def get_order_by_id(self, order_id: int) -> Order:
        """Retrieve a single order by ID.

        Args:
            order_id: The unique order identifier.

        Returns:
            The Order domain object.

        Raises:
            OrderNotFoundError: If no order exists with the given ID.
        """
        logger.info("Fetching order with ID %d", order_id)
        order = self._repository.get_by_id(order_id)
        if order is None:
            logger.warning("Order with ID %d not found", order_id)
            raise OrderNotFoundError(order_id)
        return order

    def create_order(
        self,
        guest_name: str,
        items: list[str],
    ) -> Order:
        """Create a new order.

        Maps input parameters to a domain model, validates business
        rules via the model's constructor, and persists.

        Args:
            guest_name: Name of the guest.
            items: List of item names to order.

        Returns:
            The created Order with its assigned ID.

        Raises:
            ValueError: If business validation fails.
        """
        logger.info(
            "Creating order for guest '%s' with %d items",
            guest_name,
            len(items),
        )

        # Domain model constructor enforces business rules
        order = Order(
            guest_name=guest_name,
            items=items,
            status=OrderStatus.PENDING,
        )

        created = self._repository.create(order)
        logger.info("Order created with ID %d", created.id)
        return created

    def update_order_status(
        self,
        order_id: int,
        new_status_str: str,
    ) -> Order:
        """Update the status of an existing order.

        Validates the status transition using the domain model's
        state machine before persisting.

        Args:
            order_id: The unique order identifier.
            new_status_str: The target status as a string.

        Returns:
            The updated Order.

        Raises:
            OrderNotFoundError: If the order does not exist.
            InvalidStatusTransitionError: If the transition is not allowed.
            ValueError: If the status string is invalid.
        """
        logger.info(
            "Updating order %d status to '%s'",
            order_id,
            new_status_str,
        )

        # Validate the status string
        new_status = OrderStatus.from_string(new_status_str)

        # Fetch current order
        order = self._repository.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(order_id)

        # Validate state transition via domain model
        try:
            order.transition_to(new_status)
        except ValueError:
            raise InvalidStatusTransitionError(
                order_id=order_id,
                current=order.status.value,
                target=new_status.value,
            )

        # Persist the new status
        updated = self._repository.update_status(order_id, new_status)
        if updated is None:
            raise OrderNotFoundError(order_id)

        logger.info(
            "Order %d status updated to '%s'",
            order_id,
            new_status.value,
        )
        return updated

    def delete_order(self, order_id: int) -> bool:
        """Delete an order by ID.

        Args:
            order_id: The unique order identifier.

        Returns:
            True if the order was deleted.

        Raises:
            OrderNotFoundError: If the order does not exist.
        """
        logger.info("Deleting order %d", order_id)
        deleted = self._repository.delete(order_id)
        if not deleted:
            raise OrderNotFoundError(order_id)
        logger.info("Order %d deleted", order_id)
        return True