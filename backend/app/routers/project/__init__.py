"""Project domain routers."""

from app.routers.project.project_router import router as project_router
from app.routers.project.member_router import router as member_router

__all__ = [
    "project_router",
    "member_router",
]
