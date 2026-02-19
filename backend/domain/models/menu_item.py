"""MenuItem domain model — pure business object.

This module defines the core MenuItem entity.
No infrastructure dependencies.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class MenuItem:
    """A menu item available for ordering.

    Attributes:
        id: Unique identifier (None for unsaved items).
        name: Display name of the menu item.
        description: Optional description of the item.
        price: Price in the system's base currency.
    """

    name: str
    price: float
    description: str = ""
    id: Optional[int] = None

    def __post_init__(self) -> None:
        """Validate business invariants on construction."""
        self._validate()

    def _validate(self) -> None:
        """Enforce business rules.

        Raises:
            ValueError: If any business invariant is violated.
        """
        if not self.name or not self.name.strip():
            msg = "Menu item name must not be empty."
            raise ValueError(msg)

        if self.price < 0:
            msg = f"Price must be non-negative, got {self.price}."
            raise ValueError(msg)

        self.name = self.name.strip()
        self.description = self.description.strip()
