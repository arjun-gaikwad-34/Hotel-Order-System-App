"""Menu endpoints — thin HTTP handlers.

Each handler: parse request → call service → map to response DTO → return.
No business logic. No database access.
"""

from __future__ import annotations

import logging
from typing import Annotated

from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from fastapi import Path
from fastapi import status

from backend.api.v1.dependencies import get_menu_service
from backend.domain.services.menu_service import MenuItemNotFoundError
from backend.domain.services.menu_service import MenuService
from backend.schemas.menu_dto import CreateMenuItemRequest
from backend.schemas.menu_dto import MenuItemResponse
from backend.schemas.menu_dto import MenuListResponse
from backend.schemas.menu_dto import UpdateMenuItemRequest
from backend.schemas.order_dto import MessageResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/menu", tags=["Menu"])


@router.get(
    "",
    response_model=MenuListResponse,
    summary="List all menu items",
)
def list_menu_items(
    service: Annotated[MenuService, Depends(get_menu_service)],
) -> MenuListResponse:
    """Retrieve all available menu items.

    Returns:
        A list of menu items with count.
    """
    items = service.get_all_items()
    return MenuListResponse(
        menu=[
            MenuItemResponse(
                id=item.id,  # type: ignore[arg-type]
                name=item.name,
                price=item.price,
                description=item.description,
            )
            for item in items
        ],
        count=len(items),
    )


@router.get(
    "/{item_id}",
    response_model=MenuItemResponse,
    summary="Get a single menu item",
)
def get_menu_item(
    item_id: Annotated[int, Path(ge=1, description="The menu item ID")],
    service: Annotated[MenuService, Depends(get_menu_service)],
) -> MenuItemResponse:
    """Retrieve a single menu item by its ID.

    Args:
        item_id: The unique menu item identifier.
        service: The menu service (injected).

    Returns:
        The menu item details.
    """
    try:
        item = service.get_item_by_id(item_id)
    except MenuItemNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    return MenuItemResponse(
        id=item.id,  # type: ignore[arg-type]
        name=item.name,
        price=item.price,
        description=item.description,
    )


@router.post(
    "",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new menu item",
)
def create_menu_item(
    request: CreateMenuItemRequest,
    service: Annotated[MenuService, Depends(get_menu_service)],
) -> MessageResponse:
    """Add a new menu item.

    Args:
        request: The menu item creation payload.
        service: The menu service (injected).

    Returns:
        A success message with the new item ID.
    """
    try:
        item = service.create_item(
            name=request.name,
            price=request.price,
            description=request.description,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    return MessageResponse(
        message="Menu item created successfully.",
        id=item.id,
    )


@router.patch(
    "/{item_id}",
    response_model=MenuItemResponse,
    summary="Update a menu item",
)
def update_menu_item(
    item_id: Annotated[int, Path(ge=1, description="The menu item ID")],
    request: UpdateMenuItemRequest,
    service: Annotated[MenuService, Depends(get_menu_service)],
) -> MenuItemResponse:
    """Update an existing menu item.

    Only provided fields are updated.

    Args:
        item_id: The unique menu item identifier.
        request: The update payload.
        service: The menu service (injected).

    Returns:
        The updated menu item.
    """
    try:
        item = service.update_item(
            item_id=item_id,
            name=request.name,
            price=request.price,
            description=request.description,
        )
    except MenuItemNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    return MenuItemResponse(
        id=item.id,  # type: ignore[arg-type]
        name=item.name,
        price=item.price,
        description=item.description,
    )


@router.delete(
    "/{item_id}",
    response_model=MessageResponse,
    summary="Delete a menu item",
)
def delete_menu_item(
    item_id: Annotated[int, Path(ge=1, description="The menu item ID")],
    service: Annotated[MenuService, Depends(get_menu_service)],
) -> MessageResponse:
    """Delete a menu item by its ID.

    Args:
        item_id: The unique menu item identifier.
        service: The menu service (injected).

    Returns:
        A success message.
    """
    try:
        service.delete_item(item_id)
    except MenuItemNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    return MessageResponse(message="Menu item deleted successfully.")
