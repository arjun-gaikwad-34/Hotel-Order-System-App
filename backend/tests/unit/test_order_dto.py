"""Unit tests for Order DTOs (schemas).

Tests Pydantic validation, serialization, and edge cases.
Pure unit tests — no framework, no database.
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from backend.schemas.order_dto import CreateOrderRequest
from backend.schemas.order_dto import OrderResponse
from backend.schemas.order_dto import UpdateOrderStatusRequest


class TestCreateOrderRequest:
    """Tests for CreateOrderRequest DTO validation."""

    def test_valid_request_succeeds(self) -> None:
        dto = CreateOrderRequest(
            guest_name="John Doe",
            items=["Burger", "Fries"],
        )

        assert dto.guest_name == "John Doe"
        assert dto.items == ["Burger", "Fries"]

    def test_strips_whitespace_from_guest_name(self) -> None:
        dto = CreateOrderRequest(
            guest_name="  John Doe  ",
            items=["Burger"],
        )

        assert dto.guest_name == "John Doe"

    def test_strips_whitespace_from_items(self) -> None:
        dto = CreateOrderRequest(
            guest_name="John",
            items=["  Burger  ", "  Fries  "],
        )

        assert dto.items == ["Burger", "Fries"]

    def test_filters_empty_string_items(self) -> None:
        dto = CreateOrderRequest(
            guest_name="John",
            items=["Burger", "", "Fries"],
        )

        assert dto.items == ["Burger", "Fries"]

    def test_empty_guest_name_raises_validation_error(self) -> None:
        with pytest.raises(ValidationError):
            CreateOrderRequest(guest_name="", items=["Burger"])

    def test_blank_guest_name_raises_validation_error(self) -> None:
        with pytest.raises(ValidationError):
            CreateOrderRequest(guest_name="   ", items=["Burger"])

    def test_empty_items_list_raises_validation_error(self) -> None:
        with pytest.raises(ValidationError):
            CreateOrderRequest(guest_name="John", items=[])

    def test_all_blank_items_raises_validation_error(self) -> None:
        with pytest.raises(ValidationError):
            CreateOrderRequest(guest_name="John", items=["", "  "])

    def test_missing_guest_name_raises_validation_error(self) -> None:
        with pytest.raises(ValidationError):
            CreateOrderRequest(items=["Burger"])  # type: ignore[call-arg]

    def test_missing_items_raises_validation_error(self) -> None:
        with pytest.raises(ValidationError):
            CreateOrderRequest(guest_name="John")  # type: ignore[call-arg]


class TestUpdateOrderStatusRequest:
    """Tests for UpdateOrderStatusRequest DTO validation."""

    def test_valid_status_succeeds(self) -> None:
        dto = UpdateOrderStatusRequest(status="Confirmed")
        assert dto.status == "Confirmed"

    def test_missing_status_raises_validation_error(self) -> None:
        with pytest.raises(ValidationError):
            UpdateOrderStatusRequest()  # type: ignore[call-arg]


class TestOrderResponse:
    """Tests for OrderResponse DTO serialization."""

    def test_serialization_matches_expected_shape(self) -> None:
        response = OrderResponse(
            id=1,
            guest_name="John",
            items=["Burger", "Fries"],
            status="Pending",
        )
        data = response.model_dump()

        assert data == {
            "id": 1,
            "guest_name": "John",
            "items": ["Burger", "Fries"],
            "status": "Pending",
        }
