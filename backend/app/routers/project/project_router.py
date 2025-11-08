"""Project router - API endpoints for project management."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db
from app.core.dependencies import get_current_user
from app.models.user.entities import User
from app.models.project.schemas import (
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse,
    ProjectWithMembers,
)
from app.services.project import ProjectService, MemberService

router = APIRouter()
project_service = ProjectService()
member_service = MemberService()


@router.post(
    "",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new project",
    description="Create a new project. Creator is automatically added as the first member.",
)
async def create_project(
    project_data: ProjectCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ProjectResponse:
    """Create a new project with the current user as creator."""
    project = await project_service.create_project(db, project_data, current_user)

    # Get member count for response
    member_count = await project_service.get_member_count(db, project.id)

    # Build response
    project_dict = {
        "id": project.id,
        "name": project.name,
        "description": project.description,
        "color": project.color,
        "status": project.status,
        "creator_id": project.creator_id,
        "creator": project.creator,
        "member_count": member_count,
        "created_at": project.created_at,
        "updated_at": project.updated_at,
    }

    return ProjectResponse(**project_dict)


@router.get(
    "",
    response_model=List[ProjectResponse],
    summary="Get user's projects",
    description="Get all projects where the current user is a member.",
)
async def get_projects(
    include_archived: bool = False,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[ProjectResponse]:
    """Get all projects for the current user."""
    projects = await project_service.get_user_projects(
        db, current_user.id, include_archived
    )

    # Build response with member count for each project
    response_list = []
    for project in projects:
        member_count = await project_service.get_member_count(db, project.id)
        project_dict = {
            "id": project.id,
            "name": project.name,
            "description": project.description,
            "color": project.color,
            "status": project.status,
            "creator_id": project.creator_id,
            "creator": project.creator,
            "member_count": member_count,
            "created_at": project.created_at,
            "updated_at": project.updated_at,
        }
        response_list.append(ProjectResponse(**project_dict))

    return response_list


@router.get(
    "/{project_id}",
    response_model=ProjectWithMembers,
    summary="Get project details",
    description="Get detailed information about a specific project including member list.",
)
async def get_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ProjectWithMembers:
    """Get detailed project information."""
    # Check membership
    await member_service.require_membership(db, project_id, current_user.id)

    # Get project with members
    project = await project_service.get_project_by_id(db, project_id, load_members=True)

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )

    # Get member count
    member_count = await project_service.get_member_count(db, project.id)

    # Build members response
    from app.models.project.schemas import ProjectMemberResponse
    members_response = []
    for member in project.members:
        member_dict = {
            "id": member.id,
            "project_id": member.project_id,
            "user_id": member.user_id,
            "user": member.user,
            "added_by": member.added_by,
            "joined_at": member.created_at,
        }
        members_response.append(ProjectMemberResponse(**member_dict))

    # Build project response
    project_dict = {
        "id": project.id,
        "name": project.name,
        "description": project.description,
        "color": project.color,
        "status": project.status,
        "creator_id": project.creator_id,
        "creator": project.creator,
        "member_count": member_count,
        "created_at": project.created_at,
        "updated_at": project.updated_at,
        "members": members_response,
    }

    return ProjectWithMembers(**project_dict)


@router.patch(
    "/{project_id}",
    response_model=ProjectResponse,
    summary="Update project",
    description="Update project details. Only the project creator can update the project.",
)
async def update_project(
    project_id: int,
    project_data: ProjectUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ProjectResponse:
    """Update project details."""
    # Only creator can update
    await member_service.require_creator(db, project_id, current_user.id)

    # Update project
    project = await project_service.update_project(db, project_id, project_data)

    # Get member count
    member_count = await project_service.get_member_count(db, project.id)

    # Build response
    project_dict = {
        "id": project.id,
        "name": project.name,
        "description": project.description,
        "color": project.color,
        "status": project.status,
        "creator_id": project.creator_id,
        "creator": project.creator,
        "member_count": member_count,
        "created_at": project.created_at,
        "updated_at": project.updated_at,
    }

    return ProjectResponse(**project_dict)


@router.delete(
    "/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete project",
    description="Permanently delete a project and all associated data. Only the project creator can delete the project.",
)
async def delete_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Delete a project."""
    # Only creator can delete
    await member_service.require_creator(db, project_id, current_user.id)

    # Delete project
    await project_service.delete_project(db, project_id)


@router.post(
    "/{project_id}/archive",
    response_model=ProjectResponse,
    summary="Archive project",
    description="Archive a project (soft delete). Only the project creator can archive the project.",
)
async def archive_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ProjectResponse:
    """Archive a project."""
    # Only creator can archive
    await member_service.require_creator(db, project_id, current_user.id)

    # Archive project
    project = await project_service.archive_project(db, project_id)

    # Get member count
    member_count = await project_service.get_member_count(db, project.id)

    # Build response
    project_dict = {
        "id": project.id,
        "name": project.name,
        "description": project.description,
        "color": project.color,
        "status": project.status,
        "creator_id": project.creator_id,
        "creator": project.creator,
        "member_count": member_count,
        "created_at": project.created_at,
        "updated_at": project.updated_at,
    }

    return ProjectResponse(**project_dict)


@router.post(
    "/{project_id}/unarchive",
    response_model=ProjectResponse,
    summary="Unarchive project",
    description="Restore an archived project. Only the project creator can unarchive the project.",
)
async def unarchive_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ProjectResponse:
    """Unarchive a project."""
    # Only creator can unarchive
    await member_service.require_creator(db, project_id, current_user.id)

    # Unarchive project
    project = await project_service.unarchive_project(db, project_id)

    # Get member count
    member_count = await project_service.get_member_count(db, project.id)

    # Build response
    project_dict = {
        "id": project.id,
        "name": project.name,
        "description": project.description,
        "color": project.color,
        "status": project.status,
        "creator_id": project.creator_id,
        "creator": project.creator,
        "member_count": member_count,
        "created_at": project.created_at,
        "updated_at": project.updated_at,
    }

    return ProjectResponse(**project_dict)
