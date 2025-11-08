"""Project member router - API endpoints for project membership management."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database.connection import get_db
from app.core.dependencies import get_current_user
from app.models.user.entities import User
from app.models.project.schemas import (
    ProjectMemberAdd,
    ProjectMemberResponse,
)
from app.services.project import MemberService

router = APIRouter()
member_service = MemberService()


@router.get(
    "/{project_id}/members",
    response_model=List[ProjectMemberResponse],
    summary="Get project members",
    description="Get all members of a project. Requires project membership.",
)
async def get_members(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[ProjectMemberResponse]:
    """Get all members of a project."""
    # Check membership
    await member_service.require_membership(db, project_id, current_user.id)

    # Get members
    members = await member_service.get_project_members(db, project_id)

    # Build response
    response_list = []
    for member in members:
        member_dict = {
            "id": member.id,
            "project_id": member.project_id,
            "user_id": member.user_id,
            "user": member.user,
            "added_by": member.added_by,
            "joined_at": member.created_at,
        }
        response_list.append(ProjectMemberResponse(**member_dict))

    return response_list


@router.post(
    "/{project_id}/members",
    response_model=ProjectMemberResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add project member",
    description="Add a new member to the project by email. Only the project creator can add members.",
)
async def add_member(
    project_id: int,
    member_data: ProjectMemberAdd,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ProjectMemberResponse:
    """Add a member to the project."""
    # Only creator can add members
    await member_service.require_creator(db, project_id, current_user.id)

    # Find user by email
    result = await db.execute(select(User).where(User.email == member_data.email))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with email '{member_data.email}' not found",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot add inactive user to project",
        )

    # Add member
    member = await member_service.add_member(db, project_id, user, current_user)

    # Build response
    member_dict = {
        "id": member.id,
        "project_id": member.project_id,
        "user_id": member.user_id,
        "user": member.user,
        "added_by": member.added_by,
        "joined_at": member.created_at,
    }

    return ProjectMemberResponse(**member_dict)


@router.delete(
    "/{project_id}/members/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remove project member",
    description="Remove a member from the project. Only the project creator can remove members. Cannot remove the creator.",
)
async def remove_member(
    project_id: int,
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Remove a member from the project."""
    # Only creator can remove members
    await member_service.require_creator(db, project_id, current_user.id)

    # Remove member
    await member_service.remove_member(db, project_id, user_id)
