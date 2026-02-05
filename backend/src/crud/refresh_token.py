"""
CRUD operations for RefreshToken model - FULLY ASYNC VERSION
"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from datetime import datetime, timedelta, timezone

from uuid import UUID
from typing import Optional

from src.models.refresh_token import RefreshToken
from src.config import settings


async def create_refresh_token(
    db: AsyncSession,
    user_id: UUID,
    token: str,
    user_agent: Optional[str] = None,
    ip_address: Optional[str] = None
) -> RefreshToken:
    """Create a new refresh token for a user."""
    expires_at = datetime.now(timezone.utc) + timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )
    
    db_token = RefreshToken(
        user_id=user_id,
        token=token,
        expires_at=expires_at,
        user_agent=user_agent,
        ip_address=ip_address
    )
    
    db.add(db_token)
    await db.commit()
    await db.refresh(db_token)
    return db_token


async def get_refresh_token(
    db: AsyncSession,
    token: str
) -> Optional[RefreshToken]:
    """Retrieve a refresh token by its token string."""
    result = await db.execute(
        select(RefreshToken).where(RefreshToken.token == token)
    )
    return result.scalar_one_or_none()


async def validate_refresh_token(
    db: AsyncSession,
    token: str
) -> Optional[RefreshToken]:
    """Validate a refresh token (exists, not revoked, not expired)."""
    db_token = await get_refresh_token(db, token)
    
    if db_token is None:
        return None
    
    # Check if token is valid
    if not db_token.is_valid():
        return None
    
    return db_token


async def revoke_refresh_token(
    db: AsyncSession,
    token: str
) -> bool:
    """Revoke a refresh token (used for logout)."""
    db_token = await get_refresh_token(db, token)
    
    if db_token is None:
        return False
    
    db_token.is_revoked = True
    await db.commit()
    return True


async def revoke_all_user_tokens(
    db: AsyncSession,
    user_id: UUID
) -> int:
    """Revoke all refresh tokens for a user."""
    result = await db.execute(
        select(RefreshToken).where(
            RefreshToken.user_id == user_id,
            RefreshToken.is_revoked == False
        )
    )
    tokens = result.scalars().all()
    
    count = 0
    for token in tokens:
        token.is_revoked = True
        count += 1
    
    await db.commit()
    return count


async def cleanup_expired_tokens(db: AsyncSession) -> int:
    """Delete expired refresh tokens from database."""
    result = await db.execute(
        delete(RefreshToken).where(
            RefreshToken.expires_at < datetime.now(timezone.utc)
        )
    )
    await db.commit()
    return result.rowcount


async def get_user_active_tokens_count(
    db: AsyncSession,
    user_id: UUID
) -> int:
    """Count active (non-revoked, non-expired) tokens for a user."""
    result = await db.execute(
        select(RefreshToken).where(
            RefreshToken.user_id == user_id,
            RefreshToken.is_revoked == False,
            RefreshToken.expires_at > datetime.now(timezone.utc)
        )
    )
    tokens = result.scalars().all()
    return len(tokens)


async def rotate_refresh_token(
    db: AsyncSession,
    old_token: str,
    new_token: str
) -> Optional[RefreshToken]:
    """Rotate a refresh token (revoke old, create new)."""
    # Validate old token
    old_db_token = await validate_refresh_token(db, old_token)
    if old_db_token is None:
        return None
    
    # Revoke old token
    old_db_token.is_revoked = True
    
    # Create new token
    new_db_token = await create_refresh_token(
        db,
        user_id=old_db_token.user_id,
        token=new_token,
        user_agent=old_db_token.user_agent,
        ip_address=old_db_token.ip_address
    )
    
    return new_db_token