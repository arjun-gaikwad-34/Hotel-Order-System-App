"""Integration tests for order API endpoints.

Tests the full request → router → service → repository → DB flow
using an in-memory SQLite database. Each test starts with a clean DB.

These tests validate:
  - HTTP status codes
  - Request/response shapes
  - Error handling
  - Business rule enforcement through the API
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from fastapi.testclient import TestClient


class TestCreateOrderEndpoint:
    """Tests for POST /api/v1/orders."""

    def test_create_order_with_valid_data_returns_201(
        self,
        client: TestClient,
    ) -> None:
        response = client.post(
            "/api/v1/orders",
            json={"guest_name": "John Doe", "items": ["Burger", "Fries"]},
        )

        assert response.status_code == 201
        data = response.json()
        assert data["message"] == "Order created successfully."
        assert data["id"] is not None

    def test_create_order_with_empty_items_returns_422(
        self,
        client: TestClient,
    ) -> None:
        response = client.post(
            "/api/v1/orders",
            json={"guest_name": "John Doe", "items": []},
        )

        assert response.status_code == 422

    def test_create_order_with_missing_guest_name_returns_422(
        self,
        client: TestClient,
    ) -> None:
        response = client.post(
            "/api/v1/orders",
            json={"items": ["Burger"]},
        )

        assert response.status_code == 422

    def test_create_order_with_blank_guest_name_returns_422(
        self,
        client: TestClient,
    ) -> None:
        response = client.post(
            "/api/v1/orders",
            json={"guest_name": "   ", "items": ["Burger"]},
        )

        assert response.status_code == 422


class TestListOrdersEndpoint:
    """Tests for GET /api/v1/orders."""

    def test_list_orders_returns_empty_list_initially(
        self,
        client: TestClient,
    ) -> None:
        response = client.get("/api/v1/orders")

        assert response.status_code == 200
        data = response.json()
        assert data["orders"] == []
        assert data["count"] == 0

    def test_list_orders_returns_created_orders(
        self,
        client: TestClient,
    ) -> None:
        # Arrange: create two orders
        client.post(
            "/api/v1/orders",
            json={"guest_name": "Alice", "items": ["Burger"]},
        )
        client.post(
            "/api/v1/orders",
            json={"guest_name": "Bob", "items": ["Fries"]},
        )

        # Act
        response = client.get("/api/v1/orders")

        # Assert
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 2
        assert len(data["orders"]) == 2


class TestGetOrderEndpoint:
    """Tests for GET /api/v1/orders/{order_id}."""

    def test_get_existing_order_returns_200(
        self,
        client: TestClient,
    ) -> None:
        # Arrange
        create_response = client.post(
            "/api/v1/orders",
            json={"guest_name": "Alice", "items": ["Burger"]},
        )
        order_id = create_response.json()["id"]

        # Act
        response = client.get(f"/api/v1/orders/{order_id}")

        # Assert
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == order_id
        assert data["guest_name"] == "Alice"
        assert data["items"] == ["Burger"]
        assert data["status"] == "Pending"

    def test_get_nonexistent_order_returns_404(
        self,
        client: TestClient,
    ) -> None:
        response = client.get("/api/v1/orders/9999")

        assert response.status_code == 404


class TestUpdateOrderStatusEndpoint:
    """Tests for PATCH /api/v1/orders/{order_id}/status."""

    def test_valid_status_transition_returns_200(
        self,
        client: TestClient,
    ) -> None:
        # Arrange
        create_response = client.post(
            "/api/v1/orders",
            json={"guest_name": "Alice", "items": ["Burger"]},
        )
        order_id = create_response.json()["id"]

        # Act: Pending → Confirmed
        response = client.patch(
            f"/api/v1/orders/{order_id}/status",
            json={"status": "Confirmed"},
        )

        # Assert
        assert response.status_code == 200
        assert response.json()["status"] == "Confirmed"

    def test_invalid_status_transition_returns_422(
        self,
        client: TestClient,
    ) -> None:
        # Arrange
        create_response = client.post(
            "/api/v1/orders",
            json={"guest_name": "Alice", "items": ["Burger"]},
        )
        order_id = create_response.json()["id"]

        # Act: Pending → Completed (invalid, must go through Confirmed first)
        response = client.patch(
            f"/api/v1/orders/{order_id}/status",
            json={"status": "Completed"},
        )

        # Assert
        assert response.status_code == 422

    def test_update_nonexistent_order_returns_404(
        self,
        client: TestClient,
    ) -> None:
        response = client.patch(
            "/api/v1/orders/9999/status",
            json={"status": "Confirmed"},
        )

        assert response.status_code == 404

    def test_full_lifecycle_pending_to_completed(
        self,
        client: TestClient,
    ) -> None:
        """Test the complete happy-path lifecycle of an order."""
        # Create
        create_response = client.post(
            "/api/v1/orders",
            json={"guest_name": "Alice", "items": ["Burger", "Fries"]},
        )
        order_id = create_response.json()["id"]

        # Walk through the state machine
        for target_status in ["Confirmed", "Preparing", "Ready", "Completed"]:
            response = client.patch(
                f"/api/v1/orders/{order_id}/status",
                json={"status": target_status},
            )
            assert response.status_code == 200
            assert response.json()["status"] == target_status

        # Verify final state
        final = client.get(f"/api/v1/orders/{order_id}")
        assert final.json()["status"] == "Completed"


class TestDeleteOrderEndpoint:
    """Tests for DELETE /api/v1/orders/{order_id}."""

    def test_delete_existing_order_returns_200(
        self,
        client: TestClient,
    ) -> None:
        # Arrange
        create_response = client.post(
            "/api/v1/orders",
            json={"guest_name": "Alice", "items": ["Burger"]},
        )
        order_id = create_response.json()["id"]

        # Act
        response = client.delete(f"/api/v1/orders/{order_id}")

        # Assert
        assert response.status_code == 200

        # Verify it's gone
        get_response = client.get(f"/api/v1/orders/{order_id}")
        assert get_response.status_code == 404

    def test_delete_nonexistent_order_returns_404(
        self,
        client: TestClient,
    ) -> None:
        response = client.delete("/api/v1/orders/9999")

        assert response.status_code == 404


class TestHealthEndpoint:
    """Tests for GET /health."""

    def test_health_check_returns_healthy(
        self,
        client: TestClient,
    ) -> None:
        response = client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"