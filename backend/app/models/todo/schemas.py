"""Todo domain Pydantic schemas for API requests and responses."""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict

from app.models.user.schemas import UserBasic


# ============================================================================
# TodoList Schemas
# ============================================================================


class TodoListCreate(BaseModel):
    """Schema for creating a new todo list."""

    name: str = Field(..., min_length=1, max_length=100, description="List name")
    description: Optional[str] = Field(None, max_length=500, description="List description")
    position: Optional[int] = Field(0, ge=0, description="Position for ordering")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "Design Tasks",
                "description": "All design-related tasks for the website",
                "position": 0,
            }
        }
    )


class TodoListUpdate(BaseModel):
    """Schema for updating a todo list."""

    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    position: Optional[int] = Field(None, ge=0)

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "Updated Design Tasks",
                "description": "Updated description",
            }
        }
    )


class TodoListResponse(BaseModel):
    """Schema for todo list response."""

    id: int
    name: str
    description: Optional[str] = None
    position: int
    project_id: int
    todo_count: int = 0
    completed_count: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "name": "Design Tasks",
                "description": "All design-related tasks",
                "position": 0,
                "project_id": 1,
                "todo_count": 5,
                "completed_count": 3,
                "created_at": "2025-11-08T10:00:00Z",
                "updated_at": "2025-11-08T10:00:00Z",
            }
        },
    )


# ============================================================================
# Todo Schemas
# ============================================================================


class TodoCreate(BaseModel):
    """Schema for creating a new todo."""

    title: str = Field(..., min_length=1, max_length=200, description="Todo title")
    description: Optional[str] = Field(None, description="Todo description")
    assigned_to: Optional[List[int]] = Field(
        default_factory=list, description="User IDs to assign to"
    )
    due_date: Optional[datetime] = Field(None, description="Due date")
    position: Optional[int] = Field(0, ge=0, description="Position for ordering")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Create responsive layout",
                "description": "Build responsive layout for homepage",
                "assigned_to": [1, 2],
                "due_date": "2025-11-15T23:59:59Z",
                "position": 0,
            }
        }
    )


class TodoUpdate(BaseModel):
    """Schema for updating a todo."""

    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    assigned_to: Optional[List[int]] = None
    due_date: Optional[datetime] = None
    position: Optional[int] = Field(None, ge=0)

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Updated task title",
                "assigned_to": [1, 3],
                "due_date": "2025-11-20T23:59:59Z",
            }
        }
    )


class TodoResponse(BaseModel):
    """Schema for todo response."""

    id: int
    title: str
    description: Optional[str] = None
    position: int
    completed: bool
    completed_at: Optional[datetime] = None
    completed_by: Optional[UserBasic] = None
    due_date: Optional[datetime] = None
    list_id: int
    project_id: int
    created_by: Optional[UserBasic] = None
    assignees: List[UserBasic] = []
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "title": "Create responsive layout",
                "description": "Build responsive layout for homepage",
                "position": 0,
                "completed": False,
                "completed_at": None,
                "completed_by": None,
                "due_date": "2025-11-15T23:59:59Z",
                "list_id": 1,
                "project_id": 1,
                "created_by": {
                    "id": 1,
                    "email": "varun@example.com",
                    "full_name": "Varun Bhatt",
                    "avatar_url": None,
                },
                "assignees": [
                    {
                        "id": 1,
                        "email": "varun@example.com",
                        "full_name": "Varun Bhatt",
                        "avatar_url": None,
                    }
                ],
                "created_at": "2025-11-08T10:00:00Z",
                "updated_at": "2025-11-08T10:00:00Z",
            }
        },
    )


class TodoListWithTodos(TodoListResponse):
    """Todo list response with full todo items."""

    todos: List[TodoResponse] = []

    model_config = ConfigDict(from_attributes=True)


class TodoReorder(BaseModel):
    """Schema for reordering todos."""

    todo_id: int = Field(..., description="Todo ID to reorder")
    new_position: int = Field(..., ge=0, description="New position")
    new_list_id: Optional[int] = Field(
        None, description="New list ID (if moving to different list)"
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "todo_id": 1,
                "new_position": 2,
                "new_list_id": None,
            }
        }
    )
