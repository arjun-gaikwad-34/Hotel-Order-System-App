"""Unit tests for OrderService.

Tests business logic with mocked repository.
The repository is mocked to isolate service logic from data access.

Naming convention:
    test_<method>_<scenario>_<expected_outcome>
"""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from backend.domain.models.order import Order
from backend.domain.models.order import OrderStatus
from backend.domain.services.order_service import InvalidStatusTransitionError
from backend.domain.services.order_service import OrderNotFoundError
from backend.domain.services.order_service import OrderService
from backend.tests.factories.order_factory import OrderFactory


@pytest.fixture(autouse=True)
def _reset_factories() -> None:
    """Reset factory counters before each test for isolation."""
    OrderFactory.reset()


@pytest.fixture()
def mock_repository() -> MagicMock:
    """Provide a mocked OrderRepository."""
    return MagicMock()


@pytest.fixture()
def service(mock_repository: MagicMock) -> OrderService:
    """Provide an OrderService with a mocked repository."""
    return OrderService(mock_repository)


class TestGetAllOrders:
    """Tests for OrderService.get_all_orders."""

    def test_get_all_orders_returns_empty_list_when_none_exist(
        self,
        service: OrderService,
        mock_repository: MagicMock,
    ) -> None:
        mock_repository.get_all.return_value = []

        result = service.get_all_orders()

        assert result == []
        mock_repository.get_all.assert_called_once()

    def test_get_all_orders_returns_all_orders(
        self,
        service: OrderService,
        mock_repository: MagicMock,
    ) -> None:
        expected = OrderFactory.create_batch(3)
        mock_repository.get_all.return_value = expected

        result = service.get_all_orders()

        assert len(result) == 3
        mock_repository.get_all.assert_called_once()


class TestGetOrderById:
    """Tests for OrderService.get_order_by_id."""

    def test_get_order_by_id_with_existing_id_returns_order(
        self,
        service: OrderService,
        mock_repository: MagicMock,
    ) -> None:
        expected = OrderFactory.create(id=42)
        mock_repository.get_by_id.return_value = expected

        result = service.get_order_by_id(42)

        assert result.id == 42
        mock_repository.get_by_id.assert_called_once_with(42)

    def test_get_order_by_id_with_nonexistent_id_raises_not_found(
        self,
        service: OrderService,
        mock_repository: MagicMock,
    ) -> None:
        mock_repository.get_by_id.return_value = None

        with pytest.raises(OrderNotFoundError) as exc_info:
            service.get_order_by_id(999)

        assert exc_info.value.order_id == 999


class TestCreateOrder:
    """Tests for OrderService.create_order."""

    def test_create_order_with_valid_data_persists_and_returns(
        self,
        service: OrderService,
        mock_repository: MagicMock,
    ) -> None:
        expected = OrderFactory.create(id=1, guest_name="John")
        mock_repository.create.return_value = expected

        result = service.create_order(
            guest_name="John",
            items=["Burger", "Fries"],
        )

        assert result.id == 1
        mock_repository.create.assert_called_once()

        # Verify the domain model passed to repository
        saved_order = mock_repository.create.call_args[0][0]
        assert isinstance(saved_order, Order)
        assert saved_order.guest_name == "John"
        assert saved_order.status == OrderStatus.PENDING

    def test_create_order_with_empty_items_raises_value_error(
        self,
        service: OrderService,
        mock_repository: MagicMock,
    ) -> None:
        with pytest.raises(ValueError, match="at least one item"):
            service.create_order(guest_name="John", items=[])

        mock_repository.create.assert_not_called()

    def test_create_order_with_blank_name_raises_value_error(
        self,
        service: OrderService,
        mock_repository: MagicMock,
    ) -> None:
        with pytest.raises(ValueError, match="Guest name"):
            service.create_order(guest_name="", items=["Burger"])

        mock_repository.create.assert_not_called()


class TestUpdateOrderStatus:
    """Tests for OrderService.update_order_status."""

    def test_update_status_with_valid_transition_succeeds(
        self,
        service: OrderService,
        mock_repository: MagicMock,
    ) -> None:
        existing = OrderFactory.create(id=1, status=OrderStatus.PENDING)
        updated = OrderFactory.create(id=1, status=OrderStatus.CONFIRMED)
        mock_repository.get_by_id.return_value = existing
        mock_repository.update_status.return_value = updated

        result = service.update_order_status(1, "Confirmed")

        assert result.status == OrderStatus.CONFIRMED
        mock_repository.update_status.assert_called_once_with(
            1,
            OrderStatus.CONFIRMED,
        )

    def test_update_status_with_nonexistent_order_raises_not_found(
        self,
        service: OrderService,
        mock_repository: MagicMock,
    ) -> None:
        mock_repository.get_by_id.return_value = None

        with pytest.raises(OrderNotFoundError):
            service.update_order_status(999, "Confirmed")

    def test_update_status_with_invalid_transition_raises_error(
        self,
        service: OrderService,
        mock_repository: MagicMock,
    ) -> None:
        existing = OrderFactory.create(id=1, status=OrderStatus.PENDING)
        mock_repository.get_by_id.return_value = existing

        with pytest.raises(InvalidStatusTransitionError):
            service.update_order_status(1, "Completed")

    def test_update_status_with_invalid_status_string_raises_error(
        self,
        service: OrderService,
        mock_repository: MagicMock,
    ) -> None:
        with pytest.raises(ValueError, match="Invalid order status"):
            service.update_order_status(1, "NotAStatus")


class TestDeleteOrder:
    """Tests for OrderService.delete_order."""

    def test_delete_existing_order_returns_true(
        self,
        service: OrderService,
        mock_repository: MagicMock,
    ) -> None:
        mock_repository.delete.return_value = True

        result = service.delete_order(1)

        assert result is True
        mock_repository.delete.assert_called_once_with(1)

    def test_delete_nonexistent_order_raises_not_found(
        self,
        service: OrderService,
        mock_repository: MagicMock,
    ) -> None:
        mock_repository.delete.return_value = False

        with pytest.raises(OrderNotFoundError):
            service.delete_order(999)