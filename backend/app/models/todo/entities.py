"""Todo domain entities - Database models for todo lists and todos."""

from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, Table
from sqlalchemy.orm import relationship

from app.models.shared.base import BaseModel


# Association table for many-to-many relationship between todos and users (assignees)
todo_assignees = Table(
    "todo_assignees",
    BaseModel.metadata,
    Column("todo_id", Integer, ForeignKey("todos.id", ondelete="CASCADE"), primary_key=True),
    Column("user_id", Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
)


class TodoList(BaseModel):
    """TodoList entity - Container for organizing related todos.

    A todo list belongs to a project and contains multiple todos.
    Lists can be reordered using the position field.
    """

    __tablename__ = "todo_lists"

    # Core fields
    name = Column(String(100), nullable=False)
    description = Column(String(500), nullable=True)
    position = Column(Integer, nullable=False, default=0)

    # Foreign keys
    project_id = Column(
        Integer,
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Relationships
    project = relationship("Project", back_populates="todo_lists")
    todos = relationship(
        "Todo",
        back_populates="todo_list",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<TodoList(id={self.id}, name='{self.name}', project_id={self.project_id})>"


class Todo(BaseModel):
    """Todo entity - Individual task within a todo list.

    Todos can be assigned to multiple users, have due dates, and track completion.
    They can be reordered within their list using the position field.
    """

    __tablename__ = "todos"

    # Core fields
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    position = Column(Integer, nullable=False, default=0)

    # Completion tracking
    completed = Column(Boolean, nullable=False, default=False)
    completed_at = Column(DateTime, nullable=True)
    completed_by_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    # Due date
    due_date = Column(DateTime, nullable=True)

    # Foreign keys
    list_id = Column(
        Integer,
        ForeignKey("todo_lists.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    project_id = Column(
        Integer,
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    created_by_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    # Relationships
    todo_list = relationship("TodoList", back_populates="todos")
    project = relationship("Project", back_populates="todos")
    created_by = relationship("User", foreign_keys=[created_by_id])
    completed_by = relationship("User", foreign_keys=[completed_by_id])
    assignees = relationship(
        "User",
        secondary=todo_assignees,
        backref="assigned_todos",
    )

    def __repr__(self) -> str:
        return f"<Todo(id={self.id}, title='{self.title}', completed={self.completed})>"
