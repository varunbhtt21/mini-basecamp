"""Authentication service - Business logic for JWT token management."""

from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from app.core.config import settings
from app.core.security import create_access_token, decode_access_token
from app.models.user.entities import User
from app.models.user.schemas import TokenData
from app.services.user.user_service import UserService
from app.database.connection import get_db

# OAuth2 scheme for token authentication
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


class AuthService:
    """Service layer for authentication and authorization.

    Handles:
    - JWT token generation
    - Token validation
    - Current user retrieval
    """

    def __init__(self):
        """Initialize authentication service."""
        self.user_service = UserService()

    def create_token_for_user(self, user: User) -> str:
        """Create JWT access token for a user.

        Args:
            user: User entity

        Returns:
            JWT access token string
        """
        token_data = {
            "sub": str(user.id),  # Subject (user ID)
            "email": user.email,
            "user_id": user.id,
        }

        access_token = create_access_token(
            data=token_data,
            expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
        )

        return access_token

    async def get_current_user(
        self,
        token: str = Depends(oauth2_scheme),
        db: AsyncSession = Depends(get_db),
    ) -> User:
        """Get current authenticated user from JWT token.

        This is a dependency that can be used in route handlers to get
        the currently authenticated user.

        Args:
            token: JWT access token from Authorization header
            db: Database session

        Returns:
            Current user entity

        Raises:
            HTTPException: If token is invalid or user not found
        """
        credentials_exception = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

        try:
            # Decode and validate token
            payload = decode_access_token(token)

            user_id: Optional[int] = payload.get("user_id")
            if user_id is None:
                raise credentials_exception

        except HTTPException:
            raise credentials_exception

        # Get user from database
        user = await self.user_service.get_user_by_id(db, user_id=user_id)

        if user is None:
            raise credentials_exception

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive",
            )

        return user

    async def get_current_active_user(
        self,
        current_user: User = Depends(get_current_user),
    ) -> User:
        """Get current active user.

        Additional dependency to ensure user is active.

        Args:
            current_user: Current user from get_current_user dependency

        Returns:
            Current active user

        Raises:
            HTTPException: If user is inactive
        """
        if not current_user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive",
            )

        return current_user


# Create a singleton instance for dependency injection
auth_service = AuthService()


# Dependency functions for route handlers
async def get_current_user_dep(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Dependency to get current user.

    Usage in routes:
        @router.get("/me")
        async def read_current_user(current_user: User = Depends(get_current_user_dep)):
            return current_user
    """
    return await auth_service.get_current_user(token=token, db=db)


async def get_current_active_user_dep(
    current_user: User = Depends(get_current_user_dep),
) -> User:
    """Dependency to get current active user.

    Usage in routes:
        @router.get("/protected")
        async def protected_route(user: User = Depends(get_current_active_user_dep)):
            return {"message": f"Hello {user.full_name}"}
    """
    return await auth_service.get_current_active_user(current_user=current_user)
