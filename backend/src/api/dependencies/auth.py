"""
Authentication dependencies for FastAPI routes.

Provides dependency injection for token validation and user retrieval.
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from src.database import get_db
from src.core.security import decode_token, verify_token_type
from src.crud import user as user_crud
from src.models.user import User


# OAuth2 scheme (points to the login endpoint)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
) -> User:
    """
    Dependency to retrieve the current authenticated user from JWT token.
    
    **Does NOT check if user is verified - use get_current_active_user for that.**
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Decode token
        payload = decode_token(token)
        if payload is None:
            print("DEBUG: Token decode failed (payload is None)")
            raise credentials_exception
        
        # Verify token type
        if not verify_token_type(payload, "access"):
            print(f"DEBUG: Invalid token type: {payload.get('type')}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Extract user ID
        user_id: Optional[str] = payload.get("sub")
        if user_id is None:
            print("DEBUG: No 'sub' in payload")
            raise credentials_exception
        
        # Retrieve user from database
        user = await user_crud.get_user_by_id(db, user_id)
        if user is None:
            print(f"DEBUG: User not found for ID: {user_id}")
            raise credentials_exception
        
        return user
    except Exception as e:
        # Only print if it's not the credentials exception we just raised
        if e is not credentials_exception:
            print(f"DEBUG: Auth dependency error: {str(e)}")
        raise e


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency to ensure the current user is active and verified.
    
    **This is the main dependency to use for protected endpoints.**
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user account"
        )
    
    # CRITICAL: Enforce email verification for all users
    if not current_user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Email verification required. Please verify your email to access this resource.",
            headers={"X-Verification-Required": "true"}
        )
    
    return current_user


async def get_current_user_optional_verification(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency for endpoints that work with unverified users.
    
    Use this for:
    - Viewing own profile
    - Resending verification email
    - Checking verification status
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user account"
        )
    return current_user


async def get_current_verified_user(
    current_user: User = Depends(get_current_active_user)
) -> User:
    """
    Deprecated: Use get_current_active_user instead (now includes verification).
    
    Kept for backward compatibility.
    """
    return current_user


# Optional dependency for routes that work with both authenticated and anonymous users
async def get_current_user_optional(
    token: Optional[str] = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
) -> Optional[User]:
    """
    Optional authentication - returns User if valid token, None otherwise.
    """
    if token is None:
        return None
    
    try:
        return await get_current_user(token, db)
    except HTTPException:
        return None