"""
User management API endpoints (Admin-only).

Provides CRUD operations for managing users.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from uuid import UUID

from src.database import get_db
from src.schemas.user import (
    UserPublic,
    UserCreateByAdmin,
    UserUpdate,
    UserListResponse
)
from src.schemas.auth import MessageResponse
from src.crud import user as user_crud
from src.api.dependencies.admin import get_current_admin_user, get_admin_or_self
from src.models.user import User, UserRole


router = APIRouter(prefix="/users", tags=["users"])


@router.get(
    "/",
    response_model=UserListResponse,
    summary="List all users (Admin only)",
    dependencies=[Depends(get_current_admin_user)]
)
async def list_users(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=100, description="Items per page"),
    role: Optional[UserRole] = Query(None, description="Filter by role"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    is_verified: Optional[bool] = Query(None, description="Filter by verified status"),
    db: AsyncSession = Depends(get_db)
) -> UserListResponse:
    """
    Retrieve a paginated list of all users.
    
    **Admin Only**
    
    **Query Parameters:**
    - page: Page number (default: 1)
    - page_size: Items per page (default: 50, max: 100)
    - role: Filter by role (admin/user)
    - is_active: Filter by active status
    - is_verified: Filter by verified status
    
    **Returns:**
    - Paginated list of users with metadata
    """
    skip = (page - 1) * page_size
    
    # Get users and total count
    users = await user_crud.get_users(
        db,
        skip=skip,
        limit=page_size,
        role=role,
        is_active=is_active,
        is_verified=is_verified
    )
    
    total = await user_crud.count_users(
        db,
        role=role,
        is_active=is_active,
        is_verified=is_verified
    )
    
    return UserListResponse(
        users=[UserPublic.model_validate(u) for u in users],
        total=total,
        page=page,
        page_size=page_size
    )


@router.post(
    "/",
    response_model=UserPublic,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new user (Admin only)",
    dependencies=[Depends(get_current_admin_user)]
)
async def create_user(
    user_data: UserCreateByAdmin,
    db: AsyncSession = Depends(get_db)
) -> UserPublic:
    """
    Create a new user account.
    
    **Admin Only**
    
    Admin can set:
    - Role (admin/user)
    - Active status
    - Verified status
    
    **Returns:**
    - Created user object
    """
    # Check if email exists
    existing = await user_crud.get_user_by_email(db, user_data.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Check if username exists
    existing = await user_crud.get_user_by_username(db, user_data.username)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already taken"
        )
    
    # Create user
    user = await user_crud.create_user_by_admin(db, user_data)
    
    return UserPublic.model_validate(user)


@router.get(
    "/{user_id}",
    response_model=UserPublic,
    summary="Get user by ID"
)
async def get_user(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_admin_or_self)
) -> UserPublic:
    """
    Retrieve a user by their ID.
    
    **Authorization:**
    - Admins can view any user
    - Users can only view their own profile
    
    **Returns:**
    - User object
    """
    user = await user_crud.get_user_by_id(db, user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserPublic.model_validate(user)


@router.patch(
    "/{user_id}",
    response_model=UserPublic,
    summary="Update user (Admin only)",
    dependencies=[Depends(get_current_admin_user)]
)
async def update_user(
    user_id: UUID,
    user_data: UserUpdate,
    db: AsyncSession = Depends(get_db)
) -> UserPublic:
    """
    Update user information.
    
    **Admin Only**
    
    Can update:
    - Email
    - Username
    - Role
    - Active status
    - Verified status
    
    **Returns:**
    - Updated user object
    """
    # Check if email is being changed and already exists
    if user_data.email:
        existing = await user_crud.get_user_by_email(db, user_data.email)
        if existing and existing.id != str(user_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
    
    # Check if username is being changed and already exists
    if user_data.username:
        existing = await user_crud.get_user_by_username(db, user_data.username)
        if existing and existing.id != str(user_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken"
            )
    
    # Update user
    updated_user = await user_crud.update_user(db, user_id, user_data)
    
    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserPublic.model_validate(updated_user)


@router.delete(
    "/{user_id}",
    response_model=MessageResponse,
    summary="Delete user (Admin only)",
    dependencies=[Depends(get_current_admin_user)]
)
async def delete_user(
    user_id: UUID,
    permanent: bool = Query(False, description="Permanent delete (default: soft delete)"),
    current_admin: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db)
) -> MessageResponse:
    """
    Delete a user account.
    
    **Admin Only**
    
    **Soft Delete (default):**
    - Sets is_active=False
    - User data preserved
    - Can be restored
    
    **Permanent Delete:**
    - Removes user from database
    - Cannot be undone
    - Use with caution
    
    **Returns:**
    - Success message
    """
    # Prevent admin from deleting themselves
    if str(user_id) == str(current_admin.id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot delete your own account"
        )
    
    if permanent:
        # Permanent delete
        success = await user_crud.delete_user(db, user_id)
        message = "User permanently deleted"
    else:
        # Soft delete
        user = await user_crud.soft_delete_user(db, user_id)
        success = user is not None
        message = "User deactivated (soft delete)"
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return MessageResponse(message=message)


@router.post(
    "/{user_id}/activate",
    response_model=UserPublic,
    summary="Activate user (Admin only)",
    dependencies=[Depends(get_current_admin_user)]
)
async def activate_user(
    user_id: UUID,
    db: AsyncSession = Depends(get_db)
) -> UserPublic:
    """
    Activate a deactivated user account.
    
    **Admin Only**
    
    **Returns:**
    - Activated user object
    """
    user = await user_crud.update_user(
        db,
        user_id,
        UserUpdate(is_active=True)
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserPublic.model_validate(user)


@router.post(
    "/{user_id}/verify",
    response_model=UserPublic,
    summary="Verify user email (Admin only)",
    dependencies=[Depends(get_current_admin_user)]
)
async def verify_user(
    user_id: UUID,
    db: AsyncSession = Depends(get_db)
) -> UserPublic:
    """
    Manually verify a user's email.
    
    **Admin Only**
    
    **Returns:**
    - Verified user object
    """
    user = await user_crud.update_user(
        db,
        user_id,
        UserUpdate(is_verified=True)
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserPublic.model_validate(user)


@router.post(
    "/{user_id}/promote",
    response_model=UserPublic,
    summary="Promote user to admin (Admin only)",
    dependencies=[Depends(get_current_admin_user)]
)
async def promote_to_admin(
    user_id: UUID,
    db: AsyncSession = Depends(get_db)
) -> UserPublic:
    """
    Promote a user to admin role.
    
    **Admin Only**
    
    **Returns:**
    - Updated user object with admin role
    """
    user = await user_crud.update_user(
        db,
        user_id,
        UserUpdate(role=UserRole.ADMIN)
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserPublic.model_validate(user)


@router.post(
    "/{user_id}/demote",
    response_model=UserPublic,
    summary="Demote admin to user (Admin only)",
    dependencies=[Depends(get_current_admin_user)]
)
async def demote_to_user(
    user_id: UUID,
    current_admin: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db)
) -> UserPublic:
    """
    Demote an admin to regular user role.
    
    **Admin Only**
    
    **Returns:**
    - Updated user object with user role
    """
    # Prevent admin from demoting themselves
    if str(user_id) == str(current_admin.id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot demote yourself. Ask another admin to do it."
        )
    
    user = await user_crud.update_user(
        db,
        user_id,
        UserUpdate(role=UserRole.USER)
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserPublic.model_validate(user)


@router.get(
    "/stats/overview",
    summary="Get user statistics (Admin only)",
    dependencies=[Depends(get_current_admin_user)]
)
async def get_user_stats(
    db: AsyncSession = Depends(get_db)
):
    """
    Get overview statistics about users.
    
    **Admin Only**
    
    **Returns:**
    - Total users
    - Active users
    - Verified users
    - Admin count
    """
    total = await user_crud.count_users(db)
    active = await user_crud.count_users(db, is_active=True)
    verified = await user_crud.count_users(db, is_verified=True)
    admins = await user_crud.count_users(db, role=UserRole.ADMIN)
    users = await user_crud.count_users(db, role=UserRole.USER)
    
    return {
        "total_users": total,
        "active_users": active,
        "verified_users": verified,
        "admin_count": admins,
        "regular_user_count": users,
        "inactive_users": total - active,
        "unverified_users": total - verified
    }