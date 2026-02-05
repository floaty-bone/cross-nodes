"""
Admin-only authentication dependencies.

Provides dependency injection for admin-protected routes.
"""

from fastapi import Depends, HTTPException, status
from src.api.dependencies.auth import get_current_active_user
from src.models.user import User, UserRole


async def get_current_admin_user(
    current_user: User = Depends(get_current_active_user)
) -> User:
    """
    Dependency to ensure the current user has admin privileges.
    
    Args:
        current_user: User object from get_current_active_user dependency
        
    Returns:
        Admin User object
        
    Raises:
        HTTPException: 403 if user is not an admin
    """
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required. You do not have permission to access this resource."
        )
    return current_user


async def get_admin_or_self(
    user_id: str,
    current_user: User = Depends(get_current_active_user)
) -> User:
    """
    Dependency to ensure the current user is either:
    - An admin (can access any user)
    - The user themselves (can access own data)
    
    Args:
        user_id: Target user ID to access
        current_user: Current authenticated user
        
    Returns:
        Authorized User object
        
    Raises:
        HTTPException: 403 if user is neither admin nor self
    """
    is_admin = current_user.role == UserRole.ADMIN
    is_self = current_user.id == user_id
    
    if not (is_admin or is_self):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only access your own data unless you have admin privileges."
        )
    
    return current_user