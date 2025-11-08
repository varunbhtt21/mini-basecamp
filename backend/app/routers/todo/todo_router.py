"""Todo router - API endpoints for individual todo management."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db
from app.core.dependencies import get_current_user
from app.models.user.entities import User
from app.models.todo.schemas import (
    TodoCreate,
    TodoUpdate,
    TodoResponse,
    TodoReorder,
)
from app.services.todo import TodoService, TodoListService
from app.services.project import MemberService

router = APIRouter()
todo_service = TodoService()
todolist_service = TodoListService()
member_service = MemberService()


@router.post(
    "/todo-lists/{list_id}/todos",
    response_model=TodoResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create todo",
    description="Create a new todo in a todo list. Requires project membership.",
)
async def create_todo(
    list_id: int,
    todo_data: TodoCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TodoResponse:
    """Create a new todo."""
    # Get todo list to check project membership
    todo_list = await todolist_service.get_todo_list_by_id(db, list_id)

    if not todo_list:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo list not found",
        )

    # Check project membership
    await member_service.require_membership(db, todo_list.project_id, current_user.id)

    # Create todo
    todo = await todo_service.create_todo(
        db, list_id, todo_list.project_id, todo_data, current_user
    )

    # Build response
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

    return TodoResponse(**todo_dict)


@router.get(
    "/todo-lists/{list_id}/todos",
    response_model=List[TodoResponse],
    summary="Get todos in list",
    description="Get all todos in a todo list. Requires project membership.",
)
async def get_list_todos(
    list_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[TodoResponse]:
    """Get all todos in a list."""
    # Get todo list to check project membership
    todo_list = await todolist_service.get_todo_list_by_id(db, list_id)

    if not todo_list:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo list not found",
        )

    # Check project membership
    await member_service.require_membership(db, todo_list.project_id, current_user.id)

    # Get todos
    todos = await todo_service.get_list_todos(db, list_id)

    # Build response
    response_list = []
    for todo in todos:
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
        response_list.append(TodoResponse(**todo_dict))

    return response_list


@router.get(
    "/projects/{project_id}/my-todos",
    response_model=List[TodoResponse],
    summary="Get my todos",
    description="Get all todos assigned to current user in a project. Requires project membership.",
)
async def get_my_todos(
    project_id: int,
    completed: Optional[bool] = Query(None, description="Filter by completion status"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[TodoResponse]:
    """Get todos assigned to current user."""
    # Check project membership
    await member_service.require_membership(db, project_id, current_user.id)

    # Get user's todos
    todos = await todo_service.get_user_todos(db, project_id, current_user.id, completed)

    # Build response
    response_list = []
    for todo in todos:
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
        response_list.append(TodoResponse(**todo_dict))

    return response_list


@router.patch(
    "/todos/{todo_id}",
    response_model=TodoResponse,
    summary="Update todo",
    description="Update todo details. Requires project membership.",
)
async def update_todo(
    todo_id: int,
    todo_data: TodoUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TodoResponse:
    """Update todo details."""
    # Get todo to check project membership
    todo = await todo_service.get_todo_by_id(db, todo_id)

    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found",
        )

    # Check project membership
    await member_service.require_membership(db, todo.project_id, current_user.id)

    # Update todo
    updated_todo = await todo_service.update_todo(db, todo_id, todo_data)

    # Build response
    todo_dict = {
        "id": updated_todo.id,
        "title": updated_todo.title,
        "description": updated_todo.description,
        "position": updated_todo.position,
        "completed": updated_todo.completed,
        "completed_at": updated_todo.completed_at,
        "completed_by": updated_todo.completed_by,
        "due_date": updated_todo.due_date,
        "list_id": updated_todo.list_id,
        "project_id": updated_todo.project_id,
        "created_by": updated_todo.created_by,
        "assignees": updated_todo.assignees,
        "created_at": updated_todo.created_at,
        "updated_at": updated_todo.updated_at,
    }

    return TodoResponse(**todo_dict)


@router.delete(
    "/todos/{todo_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete todo",
    description="Delete a todo. Requires project membership.",
)
async def delete_todo(
    todo_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Delete a todo."""
    # Get todo to check project membership
    todo = await todo_service.get_todo_by_id(db, todo_id)

    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found",
        )

    # Check project membership
    await member_service.require_membership(db, todo.project_id, current_user.id)

    # Delete todo
    await todo_service.delete_todo(db, todo_id)


@router.post(
    "/todos/{todo_id}/complete",
    response_model=TodoResponse,
    summary="Toggle todo completion",
    description="Mark todo as complete or incomplete. Requires project membership.",
)
async def toggle_complete(
    todo_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TodoResponse:
    """Toggle todo completion status."""
    # Get todo to check project membership
    todo = await todo_service.get_todo_by_id(db, todo_id)

    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found",
        )

    # Check project membership
    await member_service.require_membership(db, todo.project_id, current_user.id)

    # Toggle completion
    updated_todo = await todo_service.toggle_complete(db, todo_id, current_user)

    # Build response
    todo_dict = {
        "id": updated_todo.id,
        "title": updated_todo.title,
        "description": updated_todo.description,
        "position": updated_todo.position,
        "completed": updated_todo.completed,
        "completed_at": updated_todo.completed_at,
        "completed_by": updated_todo.completed_by,
        "due_date": updated_todo.due_date,
        "list_id": updated_todo.list_id,
        "project_id": updated_todo.project_id,
        "created_by": updated_todo.created_by,
        "assignees": updated_todo.assignees,
        "created_at": updated_todo.created_at,
        "updated_at": updated_todo.updated_at,
    }

    return TodoResponse(**todo_dict)


@router.patch(
    "/todos/reorder",
    response_model=TodoResponse,
    summary="Reorder todo",
    description="Reorder a todo within or between lists. Requires project membership.",
)
async def reorder_todo(
    reorder_data: TodoReorder,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TodoResponse:
    """Reorder a todo."""
    # Get todo to check project membership
    todo = await todo_service.get_todo_by_id(db, reorder_data.todo_id)

    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found",
        )

    # Check project membership
    await member_service.require_membership(db, todo.project_id, current_user.id)

    # If moving to different list, verify that list exists and is in same project
    if reorder_data.new_list_id and reorder_data.new_list_id != todo.list_id:
        new_list = await todolist_service.get_todo_list_by_id(db, reorder_data.new_list_id)
        if not new_list:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="New todo list not found",
            )
        if new_list.project_id != todo.project_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot move todo to a list in a different project",
            )

    # Reorder todo
    updated_todo = await todo_service.reorder_todo(db, reorder_data)

    # Build response
    todo_dict = {
        "id": updated_todo.id,
        "title": updated_todo.title,
        "description": updated_todo.description,
        "position": updated_todo.position,
        "completed": updated_todo.completed,
        "completed_at": updated_todo.completed_at,
        "completed_by": updated_todo.completed_by,
        "due_date": updated_todo.due_date,
        "list_id": updated_todo.list_id,
        "project_id": updated_todo.project_id,
        "created_by": updated_todo.created_by,
        "assignees": updated_todo.assignees,
        "created_at": updated_todo.created_at,
        "updated_at": updated_todo.updated_at,
    }

    return TodoResponse(**todo_dict)


@router.patch(
    "/todos/{todo_id}/complete",
    response_model=TodoResponse,
    summary="Complete todo",
    description="Mark a todo as complete. Requires project membership.",
)
async def complete_todo_endpoint(
    todo_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TodoResponse:
    """Mark a todo as complete."""
    # Get todo to check project membership
    todo = await todo_service.get_todo_by_id(db, todo_id)

    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found",
        )

    # Check project membership
    await member_service.require_membership(db, todo.project_id, current_user.id)

    # Complete the todo
    completed_todo = await todo_service.complete_todo(db, todo_id, current_user)

    # Build response
    todo_dict = {
        "id": completed_todo.id,
        "title": completed_todo.title,
        "description": completed_todo.description,
        "position": completed_todo.position,
        "completed": completed_todo.completed,
        "completed_at": completed_todo.completed_at,
        "completed_by": completed_todo.completed_by,
        "due_date": completed_todo.due_date,
        "list_id": completed_todo.list_id,
        "project_id": completed_todo.project_id,
        "created_by": completed_todo.created_by,
        "assignees": completed_todo.assignees,
        "created_at": completed_todo.created_at,
        "updated_at": completed_todo.updated_at,
    }

    return TodoResponse(**todo_dict)


@router.patch(
    "/todos/{todo_id}/uncomplete",
    response_model=TodoResponse,
    summary="Uncomplete todo",
    description="Mark a todo as incomplete. Requires project membership.",
)
async def uncomplete_todo_endpoint(
    todo_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TodoResponse:
    """Mark a todo as incomplete."""
    # Get todo to check project membership
    todo = await todo_service.get_todo_by_id(db, todo_id)

    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found",
        )

    # Check project membership
    await member_service.require_membership(db, todo.project_id, current_user.id)

    # Uncomplete the todo
    uncompleted_todo = await todo_service.uncomplete_todo(db, todo_id, current_user)

    # Build response
    todo_dict = {
        "id": uncompleted_todo.id,
        "title": uncompleted_todo.title,
        "description": uncompleted_todo.description,
        "position": uncompleted_todo.position,
        "completed": uncompleted_todo.completed,
        "completed_at": uncompleted_todo.completed_at,
        "completed_by": uncompleted_todo.completed_by,
        "due_date": uncompleted_todo.due_date,
        "list_id": uncompleted_todo.list_id,
        "project_id": uncompleted_todo.project_id,
        "created_by": uncompleted_todo.created_by,
        "assignees": uncompleted_todo.assignees,
        "created_at": uncompleted_todo.created_at,
        "updated_at": uncompleted_todo.updated_at,
    }

    return TodoResponse(**todo_dict)
