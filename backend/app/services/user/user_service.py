"""User service - Business logic for user management."""

from typing import Optional
import logging
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException, status

from app.models.user.entities import User
from app.models.user.schemas import UserRegister, UserUpdate
from app.core.security import get_password_hash, verify_password
from app.utils.validators import validate_email, validate_password_strength

# Configure logging
logger = logging.getLogger(__name__)


class UserService:
    """Service layer for user-related business logic.

    Handles:
    - User registration
    - User authentication
    - User profile management
    - User retrieval operations
    """

    async def create_user(self, db: AsyncSession, user_data: UserRegister) -> User:
        """Create a new user account.

        Args:
            db: Database session
            user_data: User registration data

        Returns:
            Created user entity

        Raises:
            HTTPException: If email already exists or validation fails
        """
        logger.info(f"Creating new user account for email: {user_data.email}")

        # Validate email format
        logger.debug("Validating email format")
        if not validate_email(user_data.email):
            logger.warning(f"Invalid email format: {user_data.email}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid email format",
            )

        # Validate password strength
        logger.debug("Validating password strength")
        is_valid, error_message = validate_password_strength(user_data.password)
        if not is_valid:
            logger.warning(f"Weak password for user {user_data.email}: {error_message}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_message,
            )

        # Check if user with email already exists
        logger.debug(f"Checking if email already exists: {user_data.email}")
        existing_user = await self.get_user_by_email(db, user_data.email)
        if existing_user:
            logger.warning(f"Email already registered: {user_data.email}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered",
            )

        # Create user with hashed password
        logger.debug("Hashing password")
        try:
            hashed_password = get_password_hash(user_data.password)
        except Exception as e:
            logger.error(f"Failed to hash password: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to process password",
            )

        logger.debug("Creating user entity")
        user = User(
            email=user_data.email.lower(),  # Normalize email to lowercase
            password_hash=hashed_password,
            full_name=user_data.full_name,
            is_active=True,
        )

        try:
            logger.debug("Adding user to database")
            db.add(user)
            await db.commit()
            await db.refresh(user)
            logger.info(f"Successfully created user with ID: {user.id}")
            return user
        except Exception as e:
            logger.error(f"Failed to save user to database: {str(e)}", exc_info=True)
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create user account",
            )

    async def authenticate_user(
        self, db: AsyncSession, email: str, password: str
    ) -> Optional[User]:
        """Authenticate a user by email and password.

        Args:
            db: Database session
            email: User's email
            password: User's plain text password

        Returns:
            User entity if authentication successful, None otherwise
        """
        logger.info(f"Authenticating user: {email}")

        user = await self.get_user_by_email(db, email.lower())

        if not user:
            logger.warning(f"User not found: {email}")
            return None

        if not verify_password(password, user.password_hash):
            logger.warning(f"Invalid password for user: {email}")
            return None

        if not user.is_active:
            logger.warning(f"User account is inactive: {email}")
            return None

        logger.info(f"User authenticated successfully: {email}")
        return user

    async def get_user_by_id(self, db: AsyncSession, user_id: int) -> Optional[User]:
        """Get user by ID.

        Args:
            db: Database session
            user_id: User ID

        Returns:
            User entity if found, None otherwise
        """
        result = await db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def get_user_by_email(self, db: AsyncSession, email: str) -> Optional[User]:
        """Get user by email address.

        Args:
            db: Database session
            email: User's email address

        Returns:
            User entity if found, None otherwise
        """
        result = await db.execute(
            select(User).where(User.email == email.lower())
        )
        return result.scalar_one_or_none()

    async def update_user(
        self, db: AsyncSession, user_id: int, user_data: UserUpdate
    ) -> User:
        """Update user profile.

        Args:
            db: Database session
            user_id: User ID to update
            user_data: Updated user data

        Returns:
            Updated user entity

        Raises:
            HTTPException: If user not found
        """
        user = await self.get_user_by_id(db, user_id)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        # Update only provided fields
        if user_data.full_name is not None:
            user.full_name = user_data.full_name

        if user_data.avatar_url is not None:
            user.avatar_url = user_data.avatar_url

        await db.commit()
        await db.refresh(user)

        return user

    async def deactivate_user(self, db: AsyncSession, user_id: int) -> User:
        """Deactivate a user account.

        Args:
            db: Database session
            user_id: User ID to deactivate

        Returns:
            Deactivated user entity

        Raises:
            HTTPException: If user not found
        """
        user = await self.get_user_by_id(db, user_id)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        user.is_active = False
        await db.commit()
        await db.refresh(user)

        return user
