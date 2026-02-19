"""Order DTOs — API request/response serialization models.

DTOs live at the API boundary only. They are never passed into the
service or repository layers. The service layer maps between DTOs
and domain models.
"""

from __future__ import annotations

from pydantic import BaseModel
from pydantic import Field
from pydantic import field_validator


class CreateOrderRequest(BaseModel):
    """Request body for creating a new order.

    Example:
        {"guest_name": "John Doe", "items": ["Burger", "Fries"]}
    """

    guest_name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Name of the guest placing the order.",
        examples=["John Doe"],
    )
    items: list[str] = Field(
        ...,
        min_length=1,
        description="List of menu item names to order.",
        examples=[["Burger", "Fries"]],
    )

    @field_validator("items")
    @classmethod
    def items_must_not_be_empty_strings(
        cls, value: list[str],
    ) -> list[str]:
        """Ensure no item in the list is an empty string."""
        cleaned = [item.strip() for item in value if item.strip()]
        if not cleaned:
            msg = "At least one non-empty item is required."
            raise ValueError(msg)
        return cleaned

    @field_validator("guest_name")
    @classmethod
    def guest_name_must_not_be_blank(cls, value: str) -> str:
        """Ensure guest name is not just whitespace."""
        stripped = value.strip()
        if not stripped:
            msg = "Guest name must not be blank."
            raise ValueError(msg)
        return stripped


class UpdateOrderStatusRequest(BaseModel):
    """Request body for updating an order's status.

    Example:
        {"status": "Confirmed"}
    """

    status: str = Field(
        ...,
        description="The new status for the order.",
        examples=["Confirmed", "Preparing", "Ready", "Completed", "Cancelled"],
    )


class OrderResponse(BaseModel):
    """Response body representing a single order.

    This is the shape returned by all order-related GET endpoints.
    """

    id: int
    guest_name: str
    items: list[str]
    status: str

    class Config:
        """Pydantic config for OrderResponse."""

        from_attributes = True


class OrderListResponse(BaseModel):
    """Response body for listing multiple orders."""

    orders: list[OrderResponse]
    count: int


class MessageResponse(BaseModel):
    """Generic success message response."""

    message: str
    id: int | None = None