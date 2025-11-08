"""TodoList router - API endpoints for todo list management."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db
from app.core.dependencies import get_current_user
from app.models.user.entities import User
from app.models.todo.schemas import (
    TodoListCreate,
    TodoListUpdate,
    TodoListResponse,
    TodoListWithTodos,
)
from app.services.todo import TodoListService
from app.services.project import MemberService

router = APIRouter()
todolist_service = TodoListService()
member_service = MemberService()


@router.post(
    "/projects/{project_id}/todo-lists",
    response_model=TodoListResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create todo list",
    description="Create a new todo list in a project. Requires project membership.",
)
async def create_todo_list(
    project_id: int,
    list_data: TodoListCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TodoListResponse:
    """Create a new todo list."""
    # Check project membership
    await member_service.require_membership(db, project_id, current_user.id)

    # Create todo list
    todo_list = await todolist_service.create_todo_list(db, project_id, list_data)

    # Get counts
    todo_count = await todolist_service.get_todo_count(db, todo_list.id)
    completed_count = await todolist_service.get_completed_count(db, todo_list.id)

    # Build response
    list_dict = {
        "id": todo_list.id,
        "name": todo_list.name,
        "description": todo_list.description,
        "position": todo_list.position,
        "project_id": todo_list.project_id,
        "todo_count": todo_count,
        "completed_count": completed_count,
        "created_at": todo_list.created_at,
        "updated_at": todo_list.updated_at,
    }

    return TodoListResponse(**list_dict)


@router.get(
    "/projects/{project_id}/todo-lists",
    response_model=List[TodoListResponse],
    summary="Get project todo lists",
    description="Get all todo lists in a project. Requires project membership.",
)
async def get_project_todo_lists(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[TodoListResponse]:
    """Get all todo lists in a project."""
    # Check project membership
    await member_service.require_membership(db, project_id, current_user.id)

    # Get todo lists
    todo_lists = await todolist_service.get_project_todo_lists(db, project_id)

    # Build response
    response_list = []
    for todo_list in todo_lists:
        todo_count = await todolist_service.get_todo_count(db, todo_list.id)
        completed_count = await todolist_service.get_completed_count(db, todo_list.id)

        list_dict = {
            "id": todo_list.id,
            "name": todo_list.name,
            "description": todo_list.description,
            "position": todo_list.position,
            "project_id": todo_list.project_id,
            "todo_count": todo_count,
            "completed_count": completed_count,
            "created_at": todo_list.created_at,
            "updated_at": todo_list.updated_at,
        }
        response_list.append(TodoListResponse(**list_dict))

    return response_list


@router.get(
    "/todo-lists/{list_id}",
    response_model=TodoListWithTodos,
    summary="Get todo list details",
    description="Get detailed information about a todo list including all todos. Requires project membership.",
)
async def get_todo_list(
    list_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TodoListWithTodos:
    """Get detailed todo list information with todos."""
    # Get todo list
    todo_list = await todolist_service.get_todo_list_by_id(db, list_id, load_todos=True)

    if not todo_list:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo list not found",
        )

    # Check project membership
    await member_service.require_membership(db, todo_list.project_id, current_user.id)

    # Get counts
    todo_count = await todolist_service.get_todo_count(db, todo_list.id)
    completed_count = await todolist_service.get_completed_count(db, todo_list.id)

    # Build todos response
    from app.models.todo.schemas import TodoResponse
    todos_response = []
    for todo in todo_list.todos:
        todo_dict = {
            "id": todo.id,
            "title": todo.title,
            "description": todo.description,
            "position": todo.position,
            "completed": todo.completed,
            "completed_at": todo.completed_at,
            "completed_by": todo.completed_by,
            "due_date": todo.due_date,
            "list_id": todo.list_id,
            "project_id": todo.project_id,
            "created_by": todo.created_by,
            "assignees": todo.assignees,
            "created_at": todo.created_at,
            "updated_at": todo.updated_at,
        }
        todos_response.append(TodoResponse(**todo_dict))

    # Build list response
    list_dict = {
        "id": todo_list.id,
        "name": todo_list.name,
        "description": todo_list.description,
        "position": todo_list.position,
        "project_id": todo_list.project_id,
        "todo_count": todo_count,
        "completed_count": completed_count,
        "created_at": todo_list.created_at,
        "updated_at": todo_list.updated_at,
        "todos": todos_response,
    }

    return TodoListWithTodos(**list_dict)


@router.patch(
    "/todo-lists/{list_id}",
    response_model=TodoListResponse,
    summary="Update todo list",
    description="Update todo list details. Requires project membership.",
)
async def update_todo_list(
    list_id: int,
    list_data: TodoListUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TodoListResponse:
    """Update todo list details."""
    # Get todo list to check project membership
    todo_list = await todolist_service.get_todo_list_by_id(db, list_id)

    if not todo_list:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo list not found",
        )

    # Check project membership
    await member_service.require_membership(db, todo_list.project_id, current_user.id)

    # Update todo list
    updated_list = await todolist_service.update_todo_list(db, list_id, list_data)

    # Get counts
    todo_count = await todolist_service.get_todo_count(db, updated_list.id)
    completed_count = await todolist_service.get_completed_count(db, updated_list.id)

    # Build response
    list_dict = {
        "id": updated_list.id,
        "name": updated_list.name,
        "description": updated_list.description,
        "position": updated_list.position,
        "project_id": updated_list.project_id,
        "todo_count": todo_count,
        "completed_count": completed_count,
        "created_at": updated_list.created_at,
        "updated_at": updated_list.updated_at,
    }

    return TodoListResponse(**list_dict)


@router.delete(
    "/todo-lists/{list_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete todo list",
    description="Delete a todo list and all its todos. Requires project membership.",
)
async def delete_todo_list(
    list_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Delete a todo list."""
    # Get todo list to check project membership
    todo_list = await todolist_service.get_todo_list_by_id(db, list_id)

    if not todo_list:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo list not found",
        )

    # Check project membership
    await member_service.require_membership(db, todo_list.project_id, current_user.id)

    # Delete todo list
    await todolist_service.delete_todo_list(db, list_id)
