"""Order domain model — pure business object.

This module defines the core Order entity and its associated value objects.
Domain models have NO infrastructure dependencies (no FastAPI, no SQLite,
no Pydantic BaseModel for serialization). They represent business truth.
"""

from __future__ import annotations

from dataclasses import dataclass
from dataclasses import field
from enum import Enum
from typing import Optional


class OrderStatus(Enum):
    """Valid states an order can be in.

    Transitions:
        PENDING → CONFIRMED → PREPARING → READY → COMPLETED
        Any state → CANCELLED (except COMPLETED)
    """

    PENDING = "Pending"
    CONFIRMED = "Confirmed"
    PREPARING = "Preparing"
    READY = "Ready"
    COMPLETED = "Completed"
    CANCELLED = "Cancelled"

    @classmethod
    def from_string(cls, value: str) -> OrderStatus:
        """Parse a string into an OrderStatus, case-insensitive.

        Args:
            value: The status string to parse.

        Returns:
            The matching OrderStatus enum member.

        Raises:
            ValueError: If the string does not match any status.
        """
        normalized = value.strip().capitalize()
        for member in cls:
            if member.value == normalized:
                return member
        valid = ", ".join(m.value for m in cls)
        msg = f"Invalid order status: '{value}'. Valid statuses: {valid}"
        raise ValueError(msg)


# Valid state transitions: current_status → set of allowed next statuses
_VALID_TRANSITIONS: dict[OrderStatus, set[OrderStatus]] = {
    OrderStatus.PENDING: {OrderStatus.CONFIRMED, OrderStatus.CANCELLED},
    OrderStatus.CONFIRMED: {OrderStatus.PREPARING, OrderStatus.CANCELLED},
    OrderStatus.PREPARING: {OrderStatus.READY, OrderStatus.CANCELLED},
    OrderStatus.READY: {OrderStatus.COMPLETED, OrderStatus.CANCELLED},
    OrderStatus.COMPLETED: set(),
    OrderStatus.CANCELLED: set(),
}


@dataclass
class Order:
    """Core order entity representing a guest's order.

    Attributes:
        id: Unique identifier (None for unsaved orders).
        guest_name: Name of the guest who placed the order.
        items: List of ordered item names.
        status: Current order status.
    """

    guest_name: str
    items: list[str]
    status: OrderStatus = OrderStatus.PENDING
    id: Optional[int] = None

    def __post_init__(self) -> None:
        """Validate business invariants on construction."""
        self._validate()

    def _validate(self) -> None:
        """Enforce business rules.

        Raises:
            ValueError: If any business invariant is violated.
        """
        if not self.guest_name or not self.guest_name.strip():
            msg = "Guest name must not be empty."
            raise ValueError(msg)

        if not self.items:
            msg = "Order must contain at least one item."
            raise ValueError(msg)

        cleaned = [item.strip() for item in self.items if item.strip()]
        if not cleaned:
            msg = "Order must contain at least one non-empty item."
            raise ValueError(msg)
        self.items = cleaned

        self.guest_name = self.guest_name.strip()

    def transition_to(self, new_status: OrderStatus) -> None:
        """Transition the order to a new status.

        Enforces the state machine defined in _VALID_TRANSITIONS.

        Args:
            new_status: The target status.

        Raises:
            ValueError: If the transition is not allowed.
        """
        allowed = _VALID_TRANSITIONS.get(self.status, set())
        if new_status not in allowed:
            msg = (
                f"Cannot transition from '{self.status.value}' "
                f"to '{new_status.value}'."
            )
            raise ValueError(msg)
        self.status = new_status

    @property
    def is_terminal(self) -> bool:
        """Whether the order is in a terminal (final) state."""
        return self.status in {OrderStatus.COMPLETED, OrderStatus.CANCELLED}

    @property
    def items_display(self) -> str:
        """Comma-separated display string for order items."""
        return ", ".join(self.items)