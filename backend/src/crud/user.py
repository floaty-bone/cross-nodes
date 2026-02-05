"""
CRUD operations for User model - FULLY ASYNC VERSION
"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional, List
from datetime import datetime

from src.models.user import User, UserRole
from src.schemas.user import UserCreate, UserUpdate, UserCreateByAdmin
from src.core.security import hash_password, verify_password


async def create_user(db: AsyncSession, user_data: UserCreate) -> User:
    """
    Create a new user with hashed password.
    
    Args:
        db: Database session
        user_data: User creation data
        
    Returns:
        Created User object
    """
    hashed_pwd = hash_password(user_data.password)
    
    db_user = User(
        email=user_data.email,
        username=user_data.username,
        hashed_password=hashed_pwd,
        role=user_data.role if hasattr(user_data, 'role') else UserRole.USER
    )
    
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user


async def create_user_by_admin(
    db: AsyncSession, 
    user_data: UserCreateByAdmin
) -> User:
    """
    Create a new user by admin (with custom settings).
    
    Args:
        db: Database session
        user_data: User creation data with admin options
        
    Returns:
        Created User object
    """
    hashed_pwd = hash_password(user_data.password)
    
    db_user = User(
        email=user_data.email,
        username=user_data.username,
        hashed_password=hashed_pwd,
        role=user_data.role,
        is_active=user_data.is_active,
        is_verified=user_data.is_verified
    )
    
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user


from uuid import UUID

async def get_user_by_id(db: AsyncSession, user_id: UUID) -> Optional[User]:
    """
    Retrieve a user by their ID.
    
    Args:
        db: Database session
        user_id: User's UUID
        
    Returns:
        User object if found, None otherwise
    """
    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    return result.scalar_one_or_none()


async def get_user_by_email(db: AsyncSession, email: str) -> Optional[User]:
    """
    Retrieve a user by their email address.
    
    Args:
        db: Database session
        email: User's email
        
    Returns:
        User object if found, None otherwise
    """
    result = await db.execute(
        select(User).where(User.email == email)
    )
    return result.scalar_one_or_none()


async def get_user_by_username(db: AsyncSession, username: str) -> Optional[User]:
    """
    Retrieve a user by their username.
    
    Args:
        db: Database session
        username: User's username
        
    Returns:
        User object if found, None otherwise
    """
    result = await db.execute(
        select(User).where(User.username == username)
    )
    return result.scalar_one_or_none()


async def get_users(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100,
    role: Optional[UserRole] = None,
    is_active: Optional[bool] = None,
    is_verified: Optional[bool] = None
) -> List[User]:
    """
    Retrieve a list of users with optional filtering.
    
    Args:
        db: Database session
        skip: Number of records to skip (pagination)
        limit: Maximum number of records to return
        role: Filter by role (optional)
        is_active: Filter by active status (optional)
        is_verified: Filter by verified status (optional)
        
    Returns:
        List of User objects
    """
    query = select(User)
    
    # Apply filters
    if role is not None:
        query = query.where(User.role == role)
    if is_active is not None:
        query = query.where(User.is_active == is_active)
    if is_verified is not None:
        query = query.where(User.is_verified == is_verified)
    
    # Apply pagination and ordering
    query = query.order_by(User.created_at.desc()).offset(skip).limit(limit)
    
    result = await db.execute(query)
    return list(result.scalars().all())


async def count_users(
    db: AsyncSession,
    role: Optional[UserRole] = None,
    is_active: Optional[bool] = None,
    is_verified: Optional[bool] = None
) -> int:
    """
    Count total number of users with optional filtering.
    
    Args:
        db: Database session
        role: Filter by role (optional)
        is_active: Filter by active status (optional)
        is_verified: Filter by verified status (optional)
        
    Returns:
        Total count of users matching criteria
    """
    query = select(func.count(User.id))
    
    # Apply filters
    if role is not None:
        query = query.where(User.role == role)
    if is_active is not None:
        query = query.where(User.is_active == is_active)
    if is_verified is not None:
        query = query.where(User.is_verified == is_verified)
    
    result = await db.execute(query)
    return result.scalar_one()


async def update_user(
    db: AsyncSession,
    user_id: UUID,
    user_data: UserUpdate
) -> Optional[User]:
    """
    Update user information.
    
    Args:
        db: Database session
        user_id: User's UUID
        user_data: Fields to update
        
    Returns:
        Updated User object if found, None otherwise
    """
    db_user = await get_user_by_id(db, user_id)
    if not db_user:
        return None
    
    # Update only provided fields
    update_data = user_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_user, field, value)
    
    db_user.updated_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(db_user)
    return db_user


async def delete_user(db: AsyncSession, user_id: UUID) -> bool:
    """
    Delete a user (soft delete by setting is_active=False recommended).
    
    Args:
        db: Database session
        user_id: User's UUID
        
    Returns:
        True if user was deleted, False if not found
    """
    db_user = await get_user_by_id(db, user_id)
    if not db_user:
        return False
    
    await db.delete(db_user)
    await db.commit()
    return True


async def soft_delete_user(db: AsyncSession, user_id: UUID) -> Optional[User]:
    """
    Soft delete a user by setting is_active=False.
    
    Args:
        db: Database session
        user_id: User's UUID
        
    Returns:
        Updated User object if found, None otherwise
    """
    db_user = await get_user_by_id(db, user_id)
    if not db_user:
        return None
    
    db_user.is_active = False
    db_user.updated_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(db_user)
    return db_user


async def change_user_password(
    db: AsyncSession,
    user_id: UUID,
    new_password: str
) -> Optional[User]:
    """
    Change a user's password.
    
    Args:
        db: Database session
        user_id: User's UUID
        new_password: New plain text password
        
    Returns:
        Updated User object if found, None otherwise
    """
    db_user = await get_user_by_id(db, user_id)
    if not db_user:
        return None
    
    db_user.hashed_password = hash_password(new_password)
    db_user.updated_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(db_user)
    return db_user


# Password verification helper (used in auth)
def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain text password against a hashed password.
    
    Args:
        plain_password: Plain text password
        hashed_password: Hashed password from database
        
    Returns:
        True if password matches, False otherwise
    """
    from src.core.security import verify_password as verify_pwd
    return verify_pwd(plain_password, hashed_password)