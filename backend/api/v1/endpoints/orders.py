"""Order endpoints — thin HTTP handlers.

Each handler follows the pattern:
  1. Parse/validate the request (via Pydantic DTO)
  2. Call the service
  3. Map the result to a response DTO
  4. Return the response

Handlers are 5–10 lines. No business logic. No database access.
"""

from __future__ import annotations

import logging
from typing import Annotated

from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from fastapi import Path
from fastapi import status

from backend.api.v1.dependencies import get_order_service
from backend.domain.services.order_service import InvalidStatusTransitionError
from backend.domain.services.order_service import OrderNotFoundError
from backend.domain.services.order_service import OrderService
from backend.schemas.order_dto import CreateOrderRequest
from backend.schemas.order_dto import MessageResponse
from backend.schemas.order_dto import OrderListResponse
from backend.schemas.order_dto import OrderResponse
from backend.schemas.order_dto import UpdateOrderStatusRequest

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.get(
    "",
    response_model=OrderListResponse,
    summary="List all orders",
)
def list_orders(
    service: Annotated[OrderService, Depends(get_order_service)],
) -> OrderListResponse:
    """Retrieve all orders in the system.

    Returns:
        A list of all orders with count.
    """
    orders = service.get_all_orders()
    return OrderListResponse(
        orders=[
            OrderResponse(
                id=o.id,  # type: ignore[arg-type]
                guest_name=o.guest_name,
                items=o.items,
                status=o.status.value,
            )
            for o in orders
        ],
        count=len(orders),
    )


@router.get(
    "/{order_id}",
    response_model=OrderResponse,
    summary="Get a single order",
)
def get_order(
    order_id: Annotated[int, Path(ge=1, description="The order ID")],
    service: Annotated[OrderService, Depends(get_order_service)],
) -> OrderResponse:
    """Retrieve a single order by its ID.

    Args:
        order_id: The unique order identifier.
        service: The order service (injected).

    Returns:
        The order details.
    """
    try:
        order = service.get_order_by_id(order_id)
    except OrderNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    return OrderResponse(
        id=order.id,  # type: ignore[arg-type]
        guest_name=order.guest_name,
        items=order.items,
        status=order.status.value,
    )


@router.post(
    "",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new order",
)
def create_order(
    request: CreateOrderRequest,
    service: Annotated[OrderService, Depends(get_order_service)],
) -> MessageResponse:
    """Place a new order.

    Args:
        request: The order creation payload.
        service: The order service (injected).

    Returns:
        A success message with the new order ID.
    """
    try:
        order = service.create_order(
            guest_name=request.guest_name,
            items=request.items,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    return MessageResponse(
        message="Order created successfully.",
        id=order.id,
    )


@router.patch(
    "/{order_id}/status",
    response_model=OrderResponse,
    summary="Update order status",
)
def update_order_status(
    order_id: Annotated[int, Path(ge=1, description="The order ID")],
    request: UpdateOrderStatusRequest,
    service: Annotated[OrderService, Depends(get_order_service)],
) -> OrderResponse:
    """Update the status of an existing order.

    Enforces the order state machine (e.g., Pending → Confirmed).

    Args:
        order_id: The unique order identifier.
        request: The status update payload.
        service: The order service (injected).

    Returns:
        The updated order.
    """
    try:
        order = service.update_order_status(order_id, request.status)
    except OrderNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except (InvalidStatusTransitionError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    return OrderResponse(
        id=order.id,  # type: ignore[arg-type]
        guest_name=order.guest_name,
        items=order.items,
        status=order.status.value,
    )


@router.delete(
    "/{order_id}",
    response_model=MessageResponse,
    summary="Delete an order",
)
def delete_order(
    order_id: Annotated[int, Path(ge=1, description="The order ID")],
    service: Annotated[OrderService, Depends(get_order_service)],
) -> MessageResponse:
    """Delete an order by its ID.

    Args:
        order_id: The unique order identifier.
        service: The order service (injected).

    Returns:
        A success message.
    """
    try:
        service.delete_order(order_id)
    except OrderNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    return MessageResponse(message="Order deleted successfully.")