"""Todo domain routers."""

from app.routers.todo.todolist_router import router as todolist_router
from app.routers.todo.todo_router import router as todo_router

__all__ = [
    "todolist_router",
    "todo_router",
]
