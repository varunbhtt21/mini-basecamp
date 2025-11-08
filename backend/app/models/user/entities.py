"""User domain entities."""

from sqlalchemy import Column, String, Integer, Boolean, Index
from sqlalchemy.orm import relationship

from app.models.shared.base import BaseModel


class User(BaseModel):
    """User entity representing a registered user in the system.

    A user can:
    - Create and manage projects
    - Be a member of multiple projects
    - Post messages, create todos, docs, and files
    - Chat with other team members
    """

    __tablename__ = "users"

    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=False)
    avatar_url = Column(String(500), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)

    # Relationships
    # Note: Using string references to avoid circular imports
    # These will be populated when related models are loaded
    created_projects = relationship(
        "Project",
        back_populates="creator",
        foreign_keys="Project.creator_id",
        cascade="all, delete-orphan",
    )

    project_memberships = relationship(
        "ProjectMember",
        back_populates="user",
        foreign_keys="ProjectMember.user_id",
        cascade="all, delete-orphan",
    )

    # TODO: Uncomment when Message domain is implemented
    # messages = relationship(
    #     "Message",
    #     back_populates="author",
    #     foreign_keys="Message.author_id",
    #     cascade="all, delete-orphan",
    # )

    # TODO: Uncomment when Message domain is implemented
    # message_comments = relationship(
    #     "MessageComment",
    #     back_populates="author",
    #     foreign_keys="MessageComment.author_id",
    #     cascade="all, delete-orphan",
    # )

    # TODO: Uncomment when File domain is implemented
    # uploaded_files = relationship(
    #     "File",
    #     back_populates="uploader",
    #     foreign_keys="File.uploader_id",
    #     cascade="all, delete-orphan",
    # )

    # TODO: Uncomment when Chat domain is implemented
    # chat_messages = relationship(
    #     "ChatMessage",
    #     back_populates="sender",
    #     foreign_keys="ChatMessage.sender_id",
    #     cascade="all, delete-orphan",
    # )

    # TODO: Uncomment when Doc domain is implemented
    # docs_authored = relationship(
    #     "Doc",
    #     back_populates="author",
    #     foreign_keys="Doc.author_id",
    #     cascade="all, delete-orphan",
    # )

    def __repr__(self) -> str:
        """String representation of User."""
        return f"<User(id={self.id}, email='{self.email}', full_name='{self.full_name}')>"


# Create indexes for common queries
Index("idx_user_email", User.email)
Index("idx_user_active", User.is_active)
