"""Todo service - Business logic for individual todo management."""

from typing import List, Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload
from fastapi import HTTPException, status

from app.models.todo.entities import Todo
from app.models.todo.schemas import TodoCreate, TodoUpdate, TodoReorder
from app.models.user.entities import User


class TodoService:
    """Service layer for individual todo management.

    Handles:
    - Creating and managing todos
    - Assigning todos to users
    - Completing todos
    - Reordering todos
    """

    async def create_todo(
        self,
        db: AsyncSession,
        list_id: int,
        project_id: int,
        todo_data: TodoCreate,
        creator: User,
    ) -> Todo:
        """Create a new todo in a list.

        Args:
            db: Database session
            list_id: Todo list ID
            project_id: Project ID
            todo_data: Todo creation data
            creator: User creating the todo

        Returns:
            Created todo entity
        """
        from sqlalchemy import func

        # If position not provided, put at end
        if todo_data.position == 0:
            # Get max position in this list
            result = await db.execute(
                select(func.max(Todo.position)).where(Todo.list_id == list_id)
            )
            max_position = result.scalar_one_or_none()
            position = (max_position or 0) + 1
        else:
            position = todo_data.position

        # Create todo
        todo = Todo(
            title=todo_data.title,
            description=todo_data.description,
            position=position,
            due_date=todo_data.due_date,
            list_id=list_id,
            project_id=project_id,
            created_by_id=creator.id,
        )

        db.add(todo)
        await db.flush()  # Get todo ID

        # Assign users if provided
        if todo_data.assigned_to:
            # Get users by IDs
            result = await db.execute(
                select(User).where(User.id.in_(todo_data.assigned_to))
            )
            users = list(result.scalars().all())
            todo.assignees = users

        await db.commit()
        await db.refresh(todo)

        # Load relationships
        await db.refresh(todo, ["assignees", "created_by"])

        return todo

    async def get_list_todos(
        self, db: AsyncSession, list_id: int
    ) -> List[Todo]:
        """Get all todos in a list.

        Args:
            db: Database session
            list_id: Todo list ID

        Returns:
            List of todos ordered by position
        """
        result = await db.execute(
            select(Todo)
            .where(Todo.list_id == list_id)
            .options(
                selectinload(Todo.assignees),
                selectinload(Todo.created_by),
                selectinload(Todo.completed_by),
            )
            .order_by(Todo.position, Todo.created_at)
        )

        return list(result.scalars().all())

    async def get_todo_by_id(
        self, db: AsyncSession, todo_id: int
    ) -> Optional[Todo]:
        """Get todo by ID.

        Args:
            db: Database session
            todo_id: Todo ID

        Returns:
            Todo entity if found, None otherwise
        """
        result = await db.execute(
            select(Todo)
            .where(Todo.id == todo_id)
            .options(
                selectinload(Todo.assignees),
                selectinload(Todo.created_by),
                selectinload(Todo.completed_by),
            )
        )

        return result.scalar_one_or_none()

    async def update_todo(
        self, db: AsyncSession, todo_id: int, todo_data: TodoUpdate
    ) -> Todo:
        """Update todo details.

        Args:
            db: Database session
            todo_id: Todo ID to update
            todo_data: Updated todo data

        Returns:
            Updated todo entity

        Raises:
            HTTPException: If todo not found
        """
        todo = await self.get_todo_by_id(db, todo_id)

        if not todo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Todo not found",
            )

        # Update only provided fields
        if todo_data.title is not None:
            todo.title = todo_data.title

        if todo_data.description is not None:
            todo.description = todo_data.description

        if todo_data.due_date is not None:
            todo.due_date = todo_data.due_date

        if todo_data.position is not None:
            todo.position = todo_data.position

        # Update assignees if provided
        if todo_data.assigned_to is not None:
            if todo_data.assigned_to:
                # Get users by IDs
                result = await db.execute(
                    select(User).where(User.id.in_(todo_data.assigned_to))
                )
                users = list(result.scalars().all())
                todo.assignees = users
            else:
                # Clear assignees
                todo.assignees = []

        await db.commit()
        await db.refresh(todo, ["assignees", "created_by", "completed_by"])

        return todo

    async def delete_todo(self, db: AsyncSession, todo_id: int) -> None:
        """Delete a todo.

        Args:
            db: Database session
            todo_id: Todo ID to delete

        Raises:
            HTTPException: If todo not found
        """
        todo = await self.get_todo_by_id(db, todo_id)

        if not todo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Todo not found",
            )

        await db.delete(todo)
        await db.commit()

    async def complete_todo(
        self, db: AsyncSession, todo_id: int, user: User
    ) -> Todo:
        """Mark a todo as complete.

        Args:
            db: Database session
            todo_id: Todo ID
            user: User completing the todo

        Returns:
            Updated todo entity

        Raises:
            HTTPException: If todo not found or already completed
        """
        todo = await self.get_todo_by_id(db, todo_id)

        if not todo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Todo not found",
            )

        if todo.completed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Todo is already completed",
            )

        # Mark as complete
        todo.completed = True
        todo.completed_at = datetime.utcnow()
        todo.completed_by_id = user.id

        await db.commit()
        await db.refresh(todo)

        return todo

    async def uncomplete_todo(
        self, db: AsyncSession, todo_id: int, user: User
    ) -> Todo:
        """Mark a todo as incomplete.

        Args:
            db: Database session
            todo_id: Todo ID
            user: User marking the todo as incomplete

        Returns:
            Updated todo entity

        Raises:
            HTTPException: If todo not found or already incomplete
        """
        todo = await self.get_todo_by_id(db, todo_id)

        if not todo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Todo not found",
            )

        if not todo.completed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Todo is already incomplete",
            )

        # Mark as incomplete
        todo.completed = False
        todo.completed_at = None
        todo.completed_by_id = None

        await db.commit()
        await db.refresh(todo)

        return todo

    async def toggle_complete(
        self, db: AsyncSession, todo_id: int, user: User
    ) -> Todo:
        """Toggle todo completion status (legacy method for backward compatibility).

        Args:
            db: Database session
            todo_id: Todo ID
            user: User completing/uncompleting the todo

        Returns:
            Updated todo entity

        Raises:
            HTTPException: If todo not found
        """
        todo = await self.get_todo_by_id(db, todo_id)

        if not todo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Todo not found",
            )

        # Toggle completion
        if todo.completed:
            # Mark as incomplete
            todo.completed = False
            todo.completed_at = None
            todo.completed_by_id = None
        else:
            # Mark as complete
            todo.completed = True
            todo.completed_at = datetime.utcnow()
            todo.completed_by_id = user.id

        await db.commit()
        await db.refresh(todo, ["assignees", "created_by", "completed_by"])

        return todo

    async def reorder_todo(
        self, db: AsyncSession, reorder_data: TodoReorder
    ) -> Todo:
        """Reorder a todo within or between lists.

        Args:
            db: Database session
            reorder_data: Reorder data (todo_id, new_position, optional new_list_id)

        Returns:
            Updated todo entity

        Raises:
            HTTPException: If todo not found
        """
        todo = await self.get_todo_by_id(db, reorder_data.todo_id)

        if not todo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Todo not found",
            )

        # Update position
        todo.position = reorder_data.new_position

        # Move to different list if specified
        if reorder_data.new_list_id and reorder_data.new_list_id != todo.list_id:
            todo.list_id = reorder_data.new_list_id

        await db.commit()
        await db.refresh(todo, ["assignees", "created_by", "completed_by"])

        return todo

    async def get_user_todos(
        self, db: AsyncSession, project_id: int, user_id: int, completed: Optional[bool] = None
    ) -> List[Todo]:
        """Get todos assigned to a user in a project.

        Args:
            db: Database session
            project_id: Project ID
            user_id: User ID
            completed: Filter by completion status (None = all)

        Returns:
            List of todos
        """
        from app.models.todo.entities import todo_assignees

        query = (
            select(Todo)
            .join(todo_assignees, Todo.id == todo_assignees.c.todo_id)
            .where(
                and_(
                    Todo.project_id == project_id,
                    todo_assignees.c.user_id == user_id,
                )
            )
            .options(
                selectinload(Todo.assignees),
                selectinload(Todo.created_by),
                selectinload(Todo.completed_by),
            )
            .order_by(Todo.due_date.asc().nullslast(), Todo.created_at)
        )

        if completed is not None:
            query = query.where(Todo.completed == completed)

        result = await db.execute(query)
        return list(result.scalars().all())
