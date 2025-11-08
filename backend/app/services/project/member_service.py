"""Project member service - Business logic for project membership."""

from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload
from fastapi import HTTPException, status

from app.models.project.entities import Project, ProjectMember
from app.models.user.entities import User


class MemberService:
    """Service layer for project membership management.

    Handles:
    - Adding/removing members
    - Membership validation
    - Permission checks
    """

    async def add_member(
        self, db: AsyncSession, project_id: int, user: User, added_by: User
    ) -> ProjectMember:
        """Add a user as member to a project.

        Args:
            db: Database session
            project_id: Project ID
            user: User to add as member
            added_by: User adding the member

        Returns:
            Created project member

        Raises:
            HTTPException: If user is already a member
        """
        # Check if user is already a member
        existing = await self.is_member(db, project_id, user.id)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User is already a member of this project",
            )

        # Create membership
        member = ProjectMember(
            project_id=project_id,
            user_id=user.id,
            added_by=added_by.id,
        )

        db.add(member)
        await db.commit()
        await db.refresh(member)

        # Load user relationship
        await db.refresh(member, ["user"])

        return member

    async def remove_member(
        self, db: AsyncSession, project_id: int, user_id: int
    ) -> None:
        """Remove a member from a project.

        Args:
            db: Database session
            project_id: Project ID
            user_id: User ID to remove

        Raises:
            HTTPException: If member not found or trying to remove creator
        """
        # Get the project to check creator
        project_query = await db.execute(
            select(Project).where(Project.id == project_id)
        )
        project = project_query.scalar_one_or_none()

        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found",
            )

        # Cannot remove the creator
        if project.creator_id == user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot remove project creator from project",
            )

        # Find and delete membership
        member_query = await db.execute(
            select(ProjectMember).where(
                and_(
                    ProjectMember.project_id == project_id,
                    ProjectMember.user_id == user_id,
                )
            )
        )
        member = member_query.scalar_one_or_none()

        if not member:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User is not a member of this project",
            )

        await db.delete(member)
        await db.commit()

    async def get_project_members(
        self, db: AsyncSession, project_id: int
    ) -> List[ProjectMember]:
        """Get all members of a project.

        Args:
            db: Database session
            project_id: Project ID

        Returns:
            List of project members with user information
        """
        result = await db.execute(
            select(ProjectMember)
            .where(ProjectMember.project_id == project_id)
            .options(selectinload(ProjectMember.user))
            .order_by(ProjectMember.created_at)
        )

        return list(result.scalars().all())

    async def is_member(
        self, db: AsyncSession, project_id: int, user_id: int
    ) -> bool:
        """Check if user is a member of a project.

        Args:
            db: Database session
            project_id: Project ID
            user_id: User ID

        Returns:
            True if user is a member, False otherwise
        """
        result = await db.execute(
            select(ProjectMember).where(
                and_(
                    ProjectMember.project_id == project_id,
                    ProjectMember.user_id == user_id,
                )
            )
        )

        return result.scalar_one_or_none() is not None

    async def is_creator(
        self, db: AsyncSession, project_id: int, user_id: int
    ) -> bool:
        """Check if user is the creator of a project.

        Args:
            db: Database session
            project_id: Project ID
            user_id: User ID

        Returns:
            True if user is the creator, False otherwise
        """
        result = await db.execute(
            select(Project).where(
                and_(
                    Project.id == project_id,
                    Project.creator_id == user_id,
                )
            )
        )

        return result.scalar_one_or_none() is not None

    async def require_membership(
        self, db: AsyncSession, project_id: int, user_id: int
    ) -> None:
        """Require that user is a member of the project.

        Args:
            db: Database session
            project_id: Project ID
            user_id: User ID

        Raises:
            HTTPException 403: If user is not a member
        """
        if not await self.is_member(db, project_id, user_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not a member of this project",
            )

    async def require_creator(
        self, db: AsyncSession, project_id: int, user_id: int
    ) -> None:
        """Require that user is the creator of the project.

        Args:
            db: Database session
            project_id: Project ID
            user_id: User ID

        Raises:
            HTTPException 403: If user is not the creator
        """
        if not await self.is_creator(db, project_id, user_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only the project creator can perform this action",
            )
