"""User domain routers."""

from app.routers.user.auth_router import router as auth_router
from app.routers.user.user_router import router as user_router

__all__ = [
    "auth_router",
    "user_router",
]
