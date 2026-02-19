"""Security utilities — authentication and authorization.

Centralizes security concerns so they are not scattered across handlers.
Implements role-based access control via dependency injection.
"""

from __future__ import annotations

from enum import Enum
from typing import Annotated

from fastapi import Depends
from fastapi import HTTPException
from fastapi import status
from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token", auto_error=False)


class UserRole(Enum):
    """Roles available in the system."""

    GUEST = "guest"
    STAFF = "staff"
    ADMIN = "admin"


class CurrentUser:
    """Represents the authenticated user context.

    Attributes:
        username: The user's identifier.
        role: The user's role.
    """

    def __init__(self, username: str, role: UserRole) -> None:
        self.username = username
        self.role = role

    def has_role(self, *roles: UserRole) -> bool:
        """Check if the user has any of the specified roles."""
        return self.role in roles


def verify_token(token: str | None) -> CurrentUser:
    """Validate a bearer token and return the authenticated user.

    This is a placeholder implementation. In production, this would
    validate a JWT or call an identity provider.

    Args:
        token: The bearer token from the Authorization header.

    Returns:
        The authenticated CurrentUser.

    Raises:
        HTTPException: If the token is missing or invalid.
    """
    if not token:
        # For development: allow unauthenticated access as guest
        return CurrentUser(username="anonymous", role=UserRole.GUEST)

    # Placeholder: map token to role for development
    role_map: dict[str, UserRole] = {
        "guest-token": UserRole.GUEST,
        "staff-token": UserRole.STAFF,
        "admin-token": UserRole.ADMIN,
    }

    role = role_map.get(token)
    if role is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return CurrentUser(username=f"{role.value}-user", role=role)


def get_current_user(
    token: Annotated[str | None, Depends(oauth2_scheme)],
) -> CurrentUser:
    """FastAPI dependency that extracts the current user from the token.

    Args:
        token: The bearer token extracted by OAuth2PasswordBearer.

    Returns:
        The authenticated CurrentUser.
    """
    return verify_token(token)


def require_role(*required_roles: UserRole):
    """Create a dependency that enforces role-based access.

    Args:
        required_roles: One or more roles that are allowed access.

    Returns:
        A FastAPI dependency function.

    Example:
        @router.get("/admin-only", dependencies=[Depends(require_role(UserRole.ADMIN))])
    """

    def role_checker(
        current_user: Annotated[CurrentUser, Depends(get_current_user)],
    ) -> CurrentUser:
        if not current_user.has_role(*required_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions.",
            )
        return current_user

    return role_checker