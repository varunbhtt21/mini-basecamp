"""Project service - Business logic for project management."""

from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from fastapi import HTTPException, status

from app.models.project.entities import Project, ProjectMember
from app.models.project.schemas import ProjectCreate, ProjectUpdate
from app.models.user.entities import User
from app.models.shared.enums import ProjectStatus


class ProjectService:
    """Service layer for project-related business logic.

    Handles:
    - Project CRUD operations
    - Project membership validation
    - Project archival
    """

    async def create_project(
        self, db: AsyncSession, project_data: ProjectCreate, creator: User
    ) -> Project:
        """Create a new project and add creator as first member.

        Args:
            db: Database session
            project_data: Project creation data
            creator: User creating the project

        Returns:
            Created project entity with creator as member
        """
        # Create project
        project = Project(
            name=project_data.name,
            description=project_data.description,
            color=project_data.color or "#4A90E2",
            status=ProjectStatus.ACTIVE,
            creator_id=creator.id,
        )

        db.add(project)
        await db.flush()  # Get project ID

        # Add creator as first member
        member = ProjectMember(
            project_id=project.id,
            user_id=creator.id,
            added_by=creator.id,
        )
        db.add(member)

        await db.commit()
        await db.refresh(project)

        return project

    async def get_user_projects(
        self, db: AsyncSession, user_id: int, include_archived: bool = False
    ) -> List[Project]:
        """Get all projects where user is a member.

        Args:
            db: Database session
            user_id: User ID
            include_archived: Whether to include archived projects

        Returns:
            List of projects
        """
        query = (
            select(Project)
            .join(ProjectMember, ProjectMember.project_id == Project.id)
            .where(ProjectMember.user_id == user_id)
            .options(selectinload(Project.creator))
        )

        if not include_archived:
            query = query.where(Project.status == ProjectStatus.ACTIVE)

        query = query.order_by(Project.updated_at.desc())

        result = await db.execute(query)
        return list(result.scalars().all())

    async def get_project_by_id(
        self, db: AsyncSession, project_id: int, load_members: bool = False
    ) -> Optional[Project]:
        """Get project by ID.

        Args:
            db: Database session
            project_id: Project ID
            load_members: Whether to eagerly load members

        Returns:
            Project entity if found, None otherwise
        """
        query = select(Project).where(Project.id == project_id)

        if load_members:
            query = query.options(
                selectinload(Project.members).selectinload(ProjectMember.user),
                selectinload(Project.creator),
            )
        else:
            query = query.options(selectinload(Project.creator))

        result = await db.execute(query)
        return result.scalar_one_or_none()

    async def update_project(
        self, db: AsyncSession, project_id: int, project_data: ProjectUpdate
    ) -> Project:
        """Update project details.

        Args:
            db: Database session
            project_id: Project ID to update
            project_data: Updated project data

        Returns:
            Updated project entity

        Raises:
            HTTPException: If project not found
        """
        project = await self.get_project_by_id(db, project_id)

        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found",
            )

        # Update only provided fields
        if project_data.name is not None:
            project.name = project_data.name

        if project_data.description is not None:
            project.description = project_data.description

        if project_data.color is not None:
            project.color = project_data.color

        if project_data.status is not None:
            project.status = project_data.status

        await db.commit()
        await db.refresh(project)

        return project

    async def delete_project(self, db: AsyncSession, project_id: int) -> None:
        """Delete a project and all related data.

        Due to cascade settings, this will delete:
        - All project members
        - All messages and comments
        - All todos and todo lists
        - All docs and versions
        - All files
        - All chat messages

        Args:
            db: Database session
            project_id: Project ID to delete

        Raises:
            HTTPException: If project not found
        """
        project = await self.get_project_by_id(db, project_id)

        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found",
            )

        await db.delete(project)
        await db.commit()

    async def archive_project(self, db: AsyncSession, project_id: int) -> Project:
        """Archive a project (soft delete).

        Args:
            db: Database session
            project_id: Project ID to archive

        Returns:
            Archived project

        Raises:
            HTTPException: If project not found
        """
        return await self.update_project(
            db,
            project_id,
            ProjectUpdate(status=ProjectStatus.ARCHIVED),
        )

    async def unarchive_project(self, db: AsyncSession, project_id: int) -> Project:
        """Unarchive a project.

        Args:
            db: Database session
            project_id: Project ID to unarchive

        Returns:
            Unarchived project

        Raises:
            HTTPException: If project not found
        """
        return await self.update_project(
            db,
            project_id,
            ProjectUpdate(status=ProjectStatus.ACTIVE),
        )

    async def get_member_count(self, db: AsyncSession, project_id: int) -> int:
        """Get count of project members.

        Args:
            db: Database session
            project_id: Project ID

        Returns:
            Number of members
        """
        result = await db.execute(
            select(func.count(ProjectMember.id)).where(
                ProjectMember.project_id == project_id
            )
        )
        return result.scalar_one()
