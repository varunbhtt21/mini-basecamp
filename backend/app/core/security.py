"""Security utilities for authentication and authorization."""

from datetime import datetime, timedelta
from typing import Optional
import hashlib
import logging
import bcrypt
from jose import JWTError, jwt
from fastapi import HTTPException, status

from app.core.config import settings

# Configure logging
logger = logging.getLogger(__name__)


def _pre_hash_password(password: str) -> str:
    """Pre-hash password with SHA256 to avoid bcrypt 72-byte limit.

    bcrypt has a maximum password length of 72 bytes. To handle longer passwords
    and ensure consistent behavior, we pre-hash all passwords with SHA256 before
    bcrypt hashing. This is a common security pattern.

    Args:
        password: Plain text password

    Returns:
        Hex digest of SHA256 hash
    """
    return hashlib.sha256(password.encode('utf-8')).hexdigest()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against a hash.

    Args:
        plain_password: Plain text password
        hashed_password: Hashed password (bcrypt hash string)

    Returns:
        True if password matches, False otherwise
    """
    try:
        logger.debug("Verifying password")
        # Pre-hash the password before bcrypt verification
        pre_hashed = _pre_hash_password(plain_password)
        # bcrypt.checkpw expects bytes for both password and hash
        result = bcrypt.checkpw(pre_hashed.encode('utf-8'), hashed_password.encode('utf-8'))
        logger.debug(f"Password verification result: {result}")
        return result
    except Exception as e:
        logger.error(f"Error verifying password: {str(e)}", exc_info=True)
        return False


def get_password_hash(password: str) -> str:
    """Hash a password using bcrypt with SHA256 pre-hashing.

    Args:
        password: Plain text password

    Returns:
        Hashed password (bcrypt hash as string)
    """
    try:
        logger.debug(f"Hashing password (length: {len(password)} chars)")
        # Pre-hash with SHA256 to avoid bcrypt 72-byte limit
        pre_hashed = _pre_hash_password(password)
        logger.debug(f"Pre-hashed password length: {len(pre_hashed)} chars, bytes: {len(pre_hashed.encode('utf-8'))} bytes")

        # Generate salt and hash the password
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(pre_hashed.encode('utf-8'), salt)

        logger.debug("Password hashing successful")
        # Return as string for database storage
        return hashed.decode('utf-8')
    except Exception as e:
        logger.error(f"Error hashing password: {str(e)}", exc_info=True)
        raise


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token.

    Args:
        data: Data to encode in the token
        expires_delta: Optional expiration time delta

    Returns:
        Encoded JWT token
    """
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    return encoded_jwt


def decode_access_token(token: str) -> dict:
    """Decode and verify a JWT access token.

    Args:
        token: JWT token to decode

    Returns:
        Decoded token payload

    Raises:
        HTTPException: If token is invalid or expired
    """
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
