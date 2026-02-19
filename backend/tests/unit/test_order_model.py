"""Unit tests for Order domain model.

Tests business invariants, state transitions, and validation.
These are pure unit tests — no database, no framework, no I/O.
"""

from __future__ import annotations

import pytest

from backend.domain.models.order import Order
from backend.domain.models.order import OrderStatus


class TestOrderCreation:
    """Tests for Order construction and validation."""

    def test_create_order_with_valid_data_succeeds(self) -> None:
        order = Order(guest_name="John Doe", items=["Burger", "Fries"])

        assert order.guest_name == "John Doe"
        assert order.items == ["Burger", "Fries"]
        assert order.status == OrderStatus.PENDING
        assert order.id is None

    def test_create_order_strips_whitespace_from_guest_name(self) -> None:
        order = Order(guest_name="  Jane Doe  ", items=["Salad"])

        assert order.guest_name == "Jane Doe"

    def test_create_order_strips_whitespace_from_items(self) -> None:
        order = Order(guest_name="Jane", items=["  Burger ", " Fries  "])

        assert order.items == ["Burger", "Fries"]

    def test_create_order_filters_empty_items(self) -> None:
        order = Order(guest_name="Jane", items=["Burger", "", "  ", "Fries"])

        assert order.items == ["Burger", "Fries"]

    def test_create_order_with_empty_guest_name_raises_error(self) -> None:
        with pytest.raises(ValueError, match="Guest name must not be empty"):
            Order(guest_name="", items=["Burger"])

    def test_create_order_with_blank_guest_name_raises_error(self) -> None:
        with pytest.raises(ValueError, match="Guest name must not be empty"):
            Order(guest_name="   ", items=["Burger"])

    def test_create_order_with_empty_items_list_raises_error(self) -> None:
        with pytest.raises(ValueError, match="at least one item"):
            Order(guest_name="Jane", items=[])

    def test_create_order_with_all_blank_items_raises_error(self) -> None:
        with pytest.raises(ValueError, match="at least one non-empty"):
            Order(guest_name="Jane", items=["", "  "])


class TestOrderStatusEnum:
    """Tests for OrderStatus enum parsing."""

    def test_from_string_with_valid_status_returns_enum(self) -> None:
        assert OrderStatus.from_string("Pending") == OrderStatus.PENDING
        assert OrderStatus.from_string("Confirmed") == OrderStatus.CONFIRMED
        assert OrderStatus.from_string("Completed") == OrderStatus.COMPLETED

    def test_from_string_is_case_insensitive(self) -> None:
        assert OrderStatus.from_string("pending") == OrderStatus.PENDING
        assert OrderStatus.from_string("COMPLETED") == OrderStatus.COMPLETED

    def test_from_string_strips_whitespace(self) -> None:
        assert OrderStatus.from_string("  Pending  ") == OrderStatus.PENDING

    def test_from_string_with_invalid_status_raises_error(self) -> None:
        with pytest.raises(ValueError, match="Invalid order status"):
            OrderStatus.from_string("InvalidStatus")


class TestOrderStateTransitions:
    """Tests for the order state machine."""

    def test_pending_to_confirmed_succeeds(self) -> None:
        order = Order(guest_name="Jane", items=["Burger"])
        order.transition_to(OrderStatus.CONFIRMED)

        assert order.status == OrderStatus.CONFIRMED

    def test_pending_to_cancelled_succeeds(self) -> None:
        order = Order(guest_name="Jane", items=["Burger"])
        order.transition_to(OrderStatus.CANCELLED)

        assert order.status == OrderStatus.CANCELLED

    def test_pending_to_completed_raises_error(self) -> None:
        order = Order(guest_name="Jane", items=["Burger"])

        with pytest.raises(ValueError, match="Cannot transition"):
            order.transition_to(OrderStatus.COMPLETED)

    def test_completed_to_any_raises_error(self) -> None:
        order = Order(
            guest_name="Jane",
            items=["Burger"],
            status=OrderStatus.COMPLETED,
        )

        with pytest.raises(ValueError, match="Cannot transition"):
            order.transition_to(OrderStatus.PENDING)

    def test_cancelled_to_any_raises_error(self) -> None:
        order = Order(
            guest_name="Jane",
            items=["Burger"],
            status=OrderStatus.CANCELLED,
        )

        with pytest.raises(ValueError, match="Cannot transition"):
            order.transition_to(OrderStatus.PENDING)

    def test_full_happy_path_transition(self) -> None:
        order = Order(guest_name="Jane", items=["Burger"])

        order.transition_to(OrderStatus.CONFIRMED)
        order.transition_to(OrderStatus.PREPARING)
        order.transition_to(OrderStatus.READY)
        order.transition_to(OrderStatus.COMPLETED)

        assert order.status == OrderStatus.COMPLETED
        assert order.is_terminal is True


class TestOrderProperties:
    """Tests for computed properties."""

    def test_is_terminal_for_completed_order(self) -> None:
        order = Order(
            guest_name="Jane",
            items=["Burger"],
            status=OrderStatus.COMPLETED,
        )
        assert order.is_terminal is True

    def test_is_terminal_for_cancelled_order(self) -> None:
        order = Order(
            guest_name="Jane",
            items=["Burger"],
            status=OrderStatus.CANCELLED,
        )
        assert order.is_terminal is True

    def test_is_not_terminal_for_pending_order(self) -> None:
        order = Order(guest_name="Jane", items=["Burger"])
        assert order.is_terminal is False

    def test_items_display_returns_comma_separated(self) -> None:
        order = Order(guest_name="Jane", items=["Burger", "Fries", "Soda"])
        assert order.items_display == "Burger, Fries, Soda"
