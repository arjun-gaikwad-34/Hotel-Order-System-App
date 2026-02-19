"""Menu DTOs — API request/response serialization models.

DTOs for menu item endpoints. Separate from the MenuItem domain model.
"""

from __future__ import annotations

from pydantic import BaseModel
from pydantic import Field
from pydantic import field_validator


class CreateMenuItemRequest(BaseModel):
    """Request body for creating a new menu item.

    Example:
        {"name": "Burger", "price": 9.99, "description": "Classic beef burger"}
    """

    name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Name of the menu item.",
        examples=["Burger"],
    )
    price: float = Field(
        ...,
        ge=0,
        description="Price of the menu item.",
        examples=[9.99],
    )
    description: str = Field(
        default="",
        max_length=500,
        description="Optional description of the menu item.",
        examples=["Classic beef burger with lettuce and tomato"],
    )

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, value: str) -> str:
        """Ensure name is not just whitespace."""
        stripped = value.strip()
        if not stripped:
            msg = "Menu item name must not be blank."
            raise ValueError(msg)
        return stripped


class UpdateMenuItemRequest(BaseModel):
    """Request body for updating a menu item."""

    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
        description="Updated name.",
    )
    price: float | None = Field(
        default=None,
        ge=0,
        description="Updated price.",
    )
    description: str | None = Field(
        default=None,
        max_length=500,
        description="Updated description.",
    )


class MenuItemResponse(BaseModel):
    """Response body representing a single menu item."""

    id: int
    name: str
    price: float
    description: str

    class Config:
        """Pydantic config for MenuItemResponse."""

        from_attributes = True


class MenuListResponse(BaseModel):
    """Response body for listing multiple menu items."""

    menu: list[MenuItemResponse]
    count: int
