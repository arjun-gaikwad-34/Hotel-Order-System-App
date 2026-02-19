"""Unit tests for MenuItem domain model.

Tests business invariants and validation.
Pure unit tests — no database, no framework.
"""

from __future__ import annotations

import pytest

from backend.domain.models.menu_item import MenuItem


class TestMenuItemCreation:
    """Tests for MenuItem construction and validation."""

    def test_create_item_with_valid_data_succeeds(self) -> None:
        item = MenuItem(name="Burger", price=9.99)

        assert item.name == "Burger"
        assert item.price == 9.99
        assert item.description == ""
        assert item.id is None

    def test_create_item_with_description_succeeds(self) -> None:
        item = MenuItem(
            name="Burger",
            price=9.99,
            description="Classic beef burger",
        )

        assert item.description == "Classic beef burger"

    def test_create_item_strips_whitespace_from_name(self) -> None:
        item = MenuItem(name="  Burger  ", price=9.99)

        assert item.name == "Burger"

    def test_create_item_with_zero_price_succeeds(self) -> None:
        item = MenuItem(name="Water", price=0.0)

        assert item.price == 0.0

    def test_create_item_with_empty_name_raises_error(self) -> None:
        with pytest.raises(ValueError, match="name must not be empty"):
            MenuItem(name="", price=9.99)

    def test_create_item_with_blank_name_raises_error(self) -> None:
        with pytest.raises(ValueError, match="name must not be empty"):
            MenuItem(name="   ", price=9.99)

    def test_create_item_with_negative_price_raises_error(self) -> None:
        with pytest.raises(ValueError, match="non-negative"):
            MenuItem(name="Burger", price=-1.0)
