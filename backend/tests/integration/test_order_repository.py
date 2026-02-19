"""Integration tests for OrderRepository.

Tests SQL correctness and data mapping against a real in-memory SQLite database.
"""

from __future__ import annotations

import sqlite3

import pytest

from backend.domain.models.order import Order
from backend.domain.models.order import OrderStatus
from backend.repository.base import DatabaseConnectionManager
from backend.repository.order_repository import OrderRepository


@pytest.fixture()
def repository(db_manager: DatabaseConnectionManager) -> OrderRepository:
    """Provide an OrderRepository backed by in-memory SQLite."""
    return OrderRepository(db_manager)


class TestOrderRepositoryCreate:
    """Tests for OrderRepository.create."""

    def test_create_order_assigns_id(
        self,
        repository: OrderRepository,
    ) -> None:
        order = Order(guest_name="Alice", items=["Burger"])

        result = repository.create(order)

        assert result.id is not None
        assert result.id > 0

    def test_create_order_persists_all_fields(
        self,
        repository: OrderRepository,
    ) -> None:
        order = Order(
            guest_name="Alice",
            items=["Burger", "Fries"],
            status=OrderStatus.PENDING,
        )

        created = repository.create(order)
        fetched = repository.get_by_id(created.id)  # type: ignore[arg-type]

        assert fetched is not None
        assert fetched.guest_name == "Alice"
        assert fetched.items == ["Burger", "Fries"]
        assert fetched.status == OrderStatus.PENDING


class TestOrderRepositoryGetAll:
    """Tests for OrderRepository.get_all."""

    def test_get_all_returns_empty_list_when_no_orders(
        self,
        repository: OrderRepository,
    ) -> None:
        result = repository.get_all()

        assert result == []

    def test_get_all_returns_all_created_orders(
        self,
        repository: OrderRepository,
    ) -> None:
        repository.create(Order(guest_name="Alice", items=["Burger"]))
        repository.create(Order(guest_name="Bob", items=["Fries"]))

        result = repository.get_all()

        assert len(result) == 2


class TestOrderRepositoryGetById:
    """Tests for OrderRepository.get_by_id."""

    def test_get_by_id_returns_none_for_nonexistent(
        self,
        repository: OrderRepository,
    ) -> None:
        result = repository.get_by_id(9999)

        assert result is None

    def test_get_by_id_returns_correct_order(
        self,
        repository: OrderRepository,
    ) -> None:
        created = repository.create(
            Order(guest_name="Alice", items=["Burger"]),
        )

        result = repository.get_by_id(created.id)  # type: ignore[arg-type]

        assert result is not None
        assert result.guest_name == "Alice"


class TestOrderRepositoryUpdateStatus:
    """Tests for OrderRepository.update_status."""

    def test_update_status_changes_status(
        self,
        repository: OrderRepository,
    ) -> None:
        created = repository.create(
            Order(guest_name="Alice", items=["Burger"]),
        )

        result = repository.update_status(
            created.id,  # type: ignore[arg-type]
            OrderStatus.CONFIRMED,
        )

        assert result is not None
        assert result.status == OrderStatus.CONFIRMED

    def test_update_status_returns_none_for_nonexistent(
        self,
        repository: OrderRepository,
    ) -> None:
        result = repository.update_status(9999, OrderStatus.CONFIRMED)

        assert result is None


class TestOrderRepositoryDelete:
    """Tests for OrderRepository.delete."""

    def test_delete_existing_order_returns_true(
        self,
        repository: OrderRepository,
    ) -> None:
        created = repository.create(
            Order(guest_name="Alice", items=["Burger"]),
        )

        result = repository.delete(created.id)  # type: ignore[arg-type]

        assert result is True

    def test_delete_nonexistent_order_returns_false(
        self,
        repository: OrderRepository,
    ) -> None:
        result = repository.delete(9999)

        assert result is False

    def test_deleted_order_is_not_retrievable(
        self,
        repository: OrderRepository,
    ) -> None:
        created = repository.create(
            Order(guest_name="Alice", items=["Burger"]),
        )
        repository.delete(created.id)  # type: ignore[arg-type]

        result = repository.get_by_id(created.id)  # type: ignore[arg-type]

        assert result is None
