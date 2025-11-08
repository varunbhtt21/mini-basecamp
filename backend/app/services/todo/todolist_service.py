"""TodoList service - Business logic for todo list management."""

from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from sqlalchemy.orm import selectinload
from fastapi import HTTPException, status

from app.models.todo.entities import TodoList, Todo
from app.models.todo.schemas import TodoListCreate, TodoListUpdate


class TodoListService:
    """Service layer for todo list management.

    Handles:
    - Creating and managing todo lists
    - Reordering lists
    - Getting lists with todo counts
    """

    async def create_todo_list(
        self, db: AsyncSession, project_id: int, list_data: TodoListCreate
    ) -> TodoList:
        """Create a new todo list in a project.

        Args:
            db: Database session
            project_id: Project ID
            list_data: Todo list creation data

        Returns:
            Created todo list entity
        """
        # If position not provided, put at end
        if list_data.position == 0:
            # Get max position
            result = await db.execute(
                select(func.max(TodoList.position)).where(
                    TodoList.project_id == project_id
                )
            )
            max_position = result.scalar_one_or_none()
            position = (max_position or 0) + 1
        else:
            position = list_data.position

        # Create todo list
        todo_list = TodoList(
            name=list_data.name,
            description=list_data.description,
            position=position,
            project_id=project_id,
        )

        db.add(todo_list)
        await db.commit()
        await db.refresh(todo_list)

        return todo_list

    async def get_project_todo_lists(
        self, db: AsyncSession, project_id: int, load_todos: bool = False
    ) -> List[TodoList]:
        """Get all todo lists for a project.

        Args:
            db: Database session
            project_id: Project ID
            load_todos: Whether to eagerly load todos

        Returns:
            List of todo lists ordered by position
        """
        query = (
            select(TodoList)
            .where(TodoList.project_id == project_id)
            .order_by(TodoList.position, TodoList.created_at)
        )

        if load_todos:
            query = query.options(
                selectinload(TodoList.todos)
                .selectinload(Todo.assignees),
                selectinload(TodoList.todos)
                .selectinload(Todo.created_by),
                selectinload(TodoList.todos)
                .selectinload(Todo.completed_by),
            )

        result = await db.execute(query)
        return list(result.scalars().all())

    async def get_todo_list_by_id(
        self, db: AsyncSession, list_id: int, load_todos: bool = False
    ) -> Optional[TodoList]:
        """Get todo list by ID.

        Args:
            db: Database session
            list_id: Todo list ID
            load_todos: Whether to eagerly load todos

        Returns:
            Todo list entity if found, None otherwise
        """
        query = select(TodoList).where(TodoList.id == list_id)

        if load_todos:
            query = query.options(
                selectinload(TodoList.todos)
                .selectinload(Todo.assignees),
                selectinload(TodoList.todos)
                .selectinload(Todo.created_by),
                selectinload(TodoList.todos)
                .selectinload(Todo.completed_by),
            )

        result = await db.execute(query)
        return result.scalar_one_or_none()

    async def update_todo_list(
        self, db: AsyncSession, list_id: int, list_data: TodoListUpdate
    ) -> TodoList:
        """Update todo list details.

        Args:
            db: Database session
            list_id: Todo list ID to update
            list_data: Updated todo list data

        Returns:
            Updated todo list entity

        Raises:
            HTTPException: If todo list not found
        """
        todo_list = await self.get_todo_list_by_id(db, list_id)

        if not todo_list:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Todo list not found",
            )

        # Update only provided fields
        if list_data.name is not None:
            todo_list.name = list_data.name

        if list_data.description is not None:
            todo_list.description = list_data.description

        if list_data.position is not None:
            todo_list.position = list_data.position

        await db.commit()
        await db.refresh(todo_list)

        return todo_list

    async def delete_todo_list(self, db: AsyncSession, list_id: int) -> None:
        """Delete a todo list and all its todos.

        Args:
            db: Database session
            list_id: Todo list ID to delete

        Raises:
            HTTPException: If todo list not found
        """
        todo_list = await self.get_todo_list_by_id(db, list_id)

        if not todo_list:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Todo list not found",
            )

        await db.delete(todo_list)
        await db.commit()

    async def get_todo_count(self, db: AsyncSession, list_id: int) -> int:
        """Get count of todos in a list.

        Args:
            db: Database session
            list_id: Todo list ID

        Returns:
            Number of todos
        """
        result = await db.execute(
            select(func.count(Todo.id)).where(Todo.list_id == list_id)
        )
        return result.scalar_one()

    async def get_completed_count(self, db: AsyncSession, list_id: int) -> int:
        """Get count of completed todos in a list.

        Args:
            db: Database session
            list_id: Todo list ID

        Returns:
            Number of completed todos
        """
        result = await db.execute(
            select(func.count(Todo.id)).where(
                and_(
                    Todo.list_id == list_id,
                    Todo.completed == True,
                )
            )
        )
        return result.scalar_one()
