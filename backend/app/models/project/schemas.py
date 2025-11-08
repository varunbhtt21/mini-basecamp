"""Project domain Pydantic schemas for API requests and responses."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict

from app.models.shared.enums import ProjectStatus
from app.models.user.schemas import UserBasic


class ProjectCreate(BaseModel):
    """Schema for creating a new project."""

    name: str = Field(..., min_length=1, max_length=100, description="Project name")
    description: Optional[str] = Field(None, max_length=500, description="Project description")
    color: Optional[str] = Field(
        "#4A90E2",
        pattern="^#[0-9A-Fa-f]{6}$",
        description="Hex color code (e.g., #4A90E2)",
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "Website Redesign",
                "description": "Complete homepage redesign project",
                "color": "#4A90E2",
            }
        }
    )


class ProjectUpdate(BaseModel):
    """Schema for updating a project."""

    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    color: Optional[str] = Field(None, pattern="^#[0-9A-Fa-f]{6}$")
    status: Optional[ProjectStatus] = None

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "Website Redesign v2",
                "description": "Updated description",
                "color": "#5BA1F2",
            }
        }
    )


class ProjectResponse(BaseModel):
    """Schema for project response."""

    id: int
    name: str
    description: Optional[str] = None
    color: str
    status: ProjectStatus
    creator_id: int
    creator: Optional[UserBasic] = None
    member_count: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "name": "Website Redesign",
                "description": "Complete homepage redesign project",
                "color": "#4A90E2",
                "status": "active",
                "creator_id": 1,
                "creator": {
                    "id": 1,
                    "email": "john@example.com",
                    "full_name": "John Doe",
                    "avatar_url": None,
                },
                "member_count": 5,
                "created_at": "2025-11-08T10:30:00Z",
                "updated_at": "2025-11-08T10:30:00Z",
            }
        },
    )


class ProjectBasic(BaseModel):
    """Minimal project information for nested responses."""

    id: int
    name: str
    color: str
    status: ProjectStatus

    model_config = ConfigDict(from_attributes=True)


class ProjectMemberAdd(BaseModel):
    """Schema for adding a member to a project."""

    email: str = Field(..., description="Email of user to add as member")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "email": "riya@example.com",
            }
        }
    )


class ProjectMemberResponse(BaseModel):
    """Schema for project member response."""

    id: int
    project_id: int
    user_id: int
    user: UserBasic
    added_by: Optional[int] = None
    joined_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "project_id": 1,
                "user_id": 2,
                "user": {
                    "id": 2,
                    "email": "riya@example.com",
                    "full_name": "Riya Sharma",
                    "avatar_url": None,
                },
                "added_by": 1,
                "joined_at": "2025-11-08T11:00:00Z",
            }
        },
    )


class ProjectWithMembers(ProjectResponse):
    """Project response with full member list."""

    members: list[ProjectMemberResponse] = []

    model_config = ConfigDict(from_attributes=True)
