"""Core dependencies for dependency injection.

This module provides reusable dependencies that can be injected
into route handlers and services.
"""

from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends

from app.database.connection import get_db
from app.models.user.entities import User
from app.services.user.auth_service import get_current_user_dep, get_current_active_user_dep


# Re-export commonly used dependencies for convenience
__all__ = [
    "get_db",
    "get_current_user",
    "get_current_active_user",
]


# Alias for cleaner imports
async def get_current_user(
    current_user: User = Depends(get_current_user_dep),
) -> User:
    """Get current authenticated user.

    Usage:
        @router.get("/protected")
        async def protected_route(user: User = Depends(get_current_user)):
            return {"user_id": user.id}
    """
    return current_user


async def get_current_active_user(
    current_user: User = Depends(get_current_active_user_dep),
) -> User:
    """Get current active user.

    Usage:
        @router.get("/active-only")
        async def active_only_route(user: User = Depends(get_current_active_user)):
            return {"user_id": user.id}
    """
    return current_user
