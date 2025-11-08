"""Authentication router - API endpoints for user authentication."""

import logging
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db
from app.models.user.schemas import UserRegister, UserLogin, UserResponse, Token
from app.models.user.entities import User
from app.services.user.user_service import UserService
from app.services.user.auth_service import auth_service, get_current_user_dep

# Configure logging
logger = logging.getLogger(__name__)

router = APIRouter()
user_service = UserService()


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserRegister,
    db: AsyncSession = Depends(get_db),
):
    """Register a new user account.

    Args:
        user_data: User registration data (email, password, full_name)
        db: Database session

    Returns:
        JWT token and user information

    Raises:
        HTTPException 400: If email already exists or validation fails
    """
    logger.info(f"Registration request received for email: {user_data.email}")

    try:
        # Create user
        user = await user_service.create_user(db, user_data)

        # Generate access token
        logger.debug("Generating access token for new user")
        access_token = auth_service.create_token_for_user(user)

        logger.info(f"User registered successfully: {user_data.email}")
        # Return token and user data
        return Token(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse.model_validate(user),
        )
    except HTTPException:
        # Re-raise HTTP exceptions from service layer
        raise
    except Exception as e:
        logger.error(f"Unexpected error during registration: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred during registration",
        )


@router.post("/login", response_model=Token)
async def login(
    user_data: UserLogin,
    db: AsyncSession = Depends(get_db),
):
    """Login with email and password.

    Args:
        user_data: Login credentials (email, password)
        db: Database session

    Returns:
        JWT token and user information

    Raises:
        HTTPException 401: If credentials are invalid
    """
    # Authenticate user
    user = await user_service.authenticate_user(db, user_data.email, user_data.password)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Generate access token
    access_token = auth_service.create_token_for_user(user)

    # Return token and user data
    return Token(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.model_validate(user),
    )


@router.post("/login/form", response_model=Token)
async def login_form(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
):
    """Login with OAuth2 password form (for Swagger UI).

    This endpoint uses OAuth2PasswordRequestForm which is compatible
    with Swagger UI's "Authorize" button.

    Args:
        form_data: OAuth2 form data (username=email, password)
        db: Database session

    Returns:
        JWT token and user information

    Raises:
        HTTPException 401: If credentials are invalid
    """
    # Authenticate user (username field contains email)
    user = await user_service.authenticate_user(db, form_data.username, form_data.password)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Generate access token
    access_token = auth_service.create_token_for_user(user)

    # Return token and user data
    return Token(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.model_validate(user),
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user(
    current_user: User = Depends(get_current_user_dep),
):
    """Get current authenticated user.

    This is a protected endpoint that requires a valid JWT token.

    Args:
        current_user: Current user from JWT token

    Returns:
        Current user information
    """
    return UserResponse.model_validate(current_user)


@router.post("/logout")
async def logout():
    """Logout endpoint.

    Note: With JWT tokens, logout is handled client-side by removing
    the token. This endpoint exists for API completeness and can be
    used for logging/analytics.

    Returns:
        Success message
    """
    return {
        "message": "Successfully logged out. Please remove the token from client storage."
    }
