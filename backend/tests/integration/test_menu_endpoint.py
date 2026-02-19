"""Integration tests for menu API endpoints.

Tests the full request → router → service → repository → DB flow
using an in-memory SQLite database.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from fastapi.testclient import TestClient


class TestCreateMenuItemEndpoint:
    """Tests for POST /api/v1/menu."""

    def test_create_menu_item_with_valid_data_returns_201(
        self,
        client: TestClient,
    ) -> None:
        response = client.post(
            "/api/v1/menu",
            json={"name": "Burger", "price": 9.99},
        )

        assert response.status_code == 201
        data = response.json()
        assert data["message"] == "Menu item created successfully."
        assert data["id"] is not None

    def test_create_menu_item_with_description_returns_201(
        self,
        client: TestClient,
    ) -> None:
        response = client.post(
            "/api/v1/menu",
            json={
                "name": "Burger",
                "price": 9.99,
                "description": "Classic beef burger",
            },
        )

        assert response.status_code == 201

    def test_create_menu_item_with_negative_price_returns_422(
        self,
        client: TestClient,
    ) -> None:
        response = client.post(
            "/api/v1/menu",
            json={"name": "Burger", "price": -1.0},
        )

        assert response.status_code == 422

    def test_create_menu_item_with_empty_name_returns_422(
        self,
        client: TestClient,
    ) -> None:
        response = client.post(
            "/api/v1/menu",
            json={"name": "", "price": 9.99},
        )

        assert response.status_code == 422


class TestListMenuEndpoint:
    """Tests for GET /api/v1/menu."""

    def test_list_menu_returns_empty_list_initially(
        self,
        client: TestClient,
    ) -> None:
        response = client.get("/api/v1/menu")

        assert response.status_code == 200
        data = response.json()
        assert data["menu"] == []
        assert data["count"] == 0

    def test_list_menu_returns_created_items(
        self,
        client: TestClient,
    ) -> None:
        client.post("/api/v1/menu", json={"name": "Burger", "price": 9.99})
        client.post("/api/v1/menu", json={"name": "Fries", "price": 4.99})

        response = client.get("/api/v1/menu")

        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 2


class TestGetMenuItemEndpoint:
    """Tests for GET /api/v1/menu/{item_id}."""

    def test_get_existing_item_returns_200(
        self,
        client: TestClient,
    ) -> None:
        create_response = client.post(
            "/api/v1/menu",
            json={"name": "Burger", "price": 9.99},
        )
        item_id = create_response.json()["id"]

        response = client.get(f"/api/v1/menu/{item_id}")

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Burger"
        assert data["price"] == 9.99

    def test_get_nonexistent_item_returns_404(
        self,
        client: TestClient,
    ) -> None:
        response = client.get("/api/v1/menu/9999")

        assert response.status_code == 404


class TestUpdateMenuItemEndpoint:
    """Tests for PATCH /api/v1/menu/{item_id}."""

    def test_update_name_returns_updated_item(
        self,
        client: TestClient,
    ) -> None:
        create_response = client.post(
            "/api/v1/menu",
            json={"name": "Burger", "price": 9.99},
        )
        item_id = create_response.json()["id"]

        response = client.patch(
            f"/api/v1/menu/{item_id}",
            json={"name": "Cheeseburger"},
        )

        assert response.status_code == 200
        assert response.json()["name"] == "Cheeseburger"
        assert response.json()["price"] == 9.99  # unchanged

    def test_update_nonexistent_item_returns_404(
        self,
        client: TestClient,
    ) -> None:
        response = client.patch(
            "/api/v1/menu/9999",
            json={"name": "NewName"},
        )

        assert response.status_code == 404


class TestDeleteMenuItemEndpoint:
    """Tests for DELETE /api/v1/menu/{item_id}."""

    def test_delete_existing_item_returns_200(
        self,
        client: TestClient,
    ) -> None:
        create_response = client.post(
            "/api/v1/menu",
            json={"name": "Burger", "price": 9.99},
        )
        item_id = create_response.json()["id"]

        response = client.delete(f"/api/v1/menu/{item_id}")

        assert response.status_code == 200

        # Verify it's gone
        get_response = client.get(f"/api/v1/menu/{item_id}")
        assert get_response.status_code == 404

    def test_delete_nonexistent_item_returns_404(
        self,
        client: TestClient,
    ) -> None:
        response = client.delete("/api/v1/menu/9999")

        assert response.status_code == 404
