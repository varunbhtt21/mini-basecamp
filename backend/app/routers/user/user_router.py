"""User router - API endpoints for user profile management."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db
from app.models.user.schemas import UserResponse, UserUpdate
from app.models.user.entities import User
from app.services.user.user_service import UserService
from app.services.user.auth_service import get_current_user_dep

router = APIRouter()
user_service = UserService()


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user_dep),
):
    """Get user by ID.

    Args:
        user_id: User ID to retrieve
        db: Database session
        current_user: Current authenticated user

    Returns:
        User information

    Raises:
        HTTPException 404: If user not found
    """
    user = await user_service.get_user_by_id(db, user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    return UserResponse.model_validate(user)


@router.patch("/me", response_model=UserResponse)
async def update_current_user(
    user_data: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user_dep),
):
    """Update current user's profile.

    This endpoint allows users to update their own profile information.

    Args:
        user_data: Updated user data (full_name, avatar_url)
        db: Database session
        current_user: Current authenticated user

    Returns:
        Updated user information
    """
    # Update current user's profile
    updated_user = await user_service.update_user(db, current_user.id, user_data)

    return UserResponse.model_validate(updated_user)


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user_dep),
):
    """Update user profile.

    Users can only update their own profile.

    Args:
        user_id: User ID to update
        user_data: Updated user data
        db: Database session
        current_user: Current authenticated user

    Returns:
        Updated user information

    Raises:
        HTTPException 403: If user tries to update another user's profile
        HTTPException 404: If user not found
    """
    # Check if user is updating their own profile
    if current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own profile",
        )

    # Update user
    updated_user = await user_service.update_user(db, user_id, user_data)

    return UserResponse.model_validate(updated_user)


@router.get("/", response_model=list[UserResponse])
async def list_users(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user_dep),
):
    """List all users (for adding members to projects).

    This endpoint is useful for searching users when adding
    members to a project.

    Args:
        skip: Number of users to skip (pagination)
        limit: Maximum number of users to return
        db: Database session
        current_user: Current authenticated user

    Returns:
        List of users
    """
    from sqlalchemy import select

    # Query users
    result = await db.execute(
        select(User)
        .where(User.is_active == True)
        .offset(skip)
        .limit(limit)
    )
    users = result.scalars().all()

    return [UserResponse.model_validate(user) for user in users]


@router.get("/search/{email}", response_model=UserResponse)
async def search_user_by_email(
    email: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user_dep),
):
    """Search for user by email.

    Useful for finding users to add as project members.

    Args:
        email: Email to search for
        db: Database session
        current_user: Current authenticated user

    Returns:
        User information

    Raises:
        HTTPException 404: If user not found
    """
    user = await user_service.get_user_by_email(db, email)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found with this email",
        )

    return UserResponse.model_validate(user)
