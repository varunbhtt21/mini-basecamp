"""Project domain entities."""

from sqlalchemy import Column, String, Integer, ForeignKey, Enum as SQLEnum, Index
from sqlalchemy.orm import relationship
import enum

from app.models.shared.base import BaseModel
from app.models.shared.enums import ProjectStatus


class Project(BaseModel):
    """Project entity representing a collaborative workspace.

    A project is the main container for all collaboration features:
    - Messages, Todos, Docs, Files, Chat all belong to a project
    - Has a creator and multiple members
    - Can be active or archived
    """

    __tablename__ = "projects"

    name = Column(String(100), nullable=False)
    description = Column(String(500), nullable=True)
    color = Column(String(7), nullable=True, default="#4A90E2")  # Hex color code
    status = Column(
        SQLEnum(ProjectStatus),
        nullable=False,
        default=ProjectStatus.ACTIVE,
    )

    # Foreign Keys
    creator_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    # Relationships
    creator = relationship(
        "User",
        back_populates="created_projects",
        foreign_keys=[creator_id],
    )

    members = relationship(
        "ProjectMember",
        back_populates="project",
        cascade="all, delete-orphan",
    )

    # TODO: Uncomment when Message domain is implemented
    # messages = relationship(
    #     "Message",
    #     back_populates="project",
    #     cascade="all, delete-orphan",
    # )

    todo_lists = relationship(
        "TodoList",
        back_populates="project",
        cascade="all, delete-orphan",
    )

    todos = relationship(
        "Todo",
        back_populates="project",
        cascade="all, delete-orphan",
    )

    # TODO: Uncomment when Doc domain is implemented
    # docs = relationship(
    #     "Doc",
    #     back_populates="project",
    #     cascade="all, delete-orphan",
    # )

    # TODO: Uncomment when File domain is implemented
    # files = relationship(
    #     "File",
    #     back_populates="project",
    #     cascade="all, delete-orphan",
    # )

    # TODO: Uncomment when Chat domain is implemented
    # chat_messages = relationship(
    #     "ChatMessage",
    #     back_populates="project",
    #     cascade="all, delete-orphan",
    # )

    def __repr__(self) -> str:
        """String representation of Project."""
        return f"<Project(id={self.id}, name='{self.name}', status='{self.status}')>"


class ProjectMember(BaseModel):
    """Project membership entity linking users to projects.

    Represents the many-to-many relationship between users and projects.
    Tracks who added the member and when they joined.
    """

    __tablename__ = "project_members"

    # Foreign Keys
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    added_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    # Relationships
    project = relationship("Project", back_populates="members")
    user = relationship(
        "User",
        back_populates="project_memberships",
        foreign_keys=[user_id],
    )
    added_by_user = relationship("User", foreign_keys=[added_by])

    def __repr__(self) -> str:
        """String representation of ProjectMember."""
        return f"<ProjectMember(project_id={self.project_id}, user_id={self.user_id})>"


# Create indexes for common queries
Index("idx_project_creator", Project.creator_id)
Index("idx_project_status", Project.status)
Index("idx_project_member_project", ProjectMember.project_id)
Index("idx_project_member_user", ProjectMember.user_id)
# Unique constraint: user can only be member of project once
Index("idx_project_member_unique", ProjectMember.project_id, ProjectMember.user_id, unique=True)
