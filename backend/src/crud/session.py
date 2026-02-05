from typing import List, Optional, Tuple
from uuid import UUID
from sqlalchemy import select, func, delete
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.session import Session
from src.schemas.session import SessionCreate, SessionUpdate

async def get_session(db: AsyncSession, session_id: UUID) -> Optional[Session]:
    """Get session by ID."""
    result = await db.execute(select(Session).where(Session.id == session_id))
    return result.scalar_one_or_none()

async def get_user_sessions(
    db: AsyncSession, 
    user_id: UUID, 
    skip: int = 0, 
    limit: int = 100
) -> List[Session]:
    """Get all sessions for a user."""
    query = select(Session).where(Session.user_id == user_id).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()

async def count_user_sessions(db: AsyncSession, user_id: UUID) -> int:
    """Count total sessions for a user."""
    query = select(func.count()).select_from(Session).where(Session.user_id == user_id)
    result = await db.execute(query)
    return result.scalar_one()

async def create_session(db: AsyncSession, session_in: SessionCreate, user_id: UUID) -> Session:
    """Create a new session."""
    db_session = Session(
        name=session_in.name,
        description=session_in.description,
        user_id=user_id
    )
    db.add(db_session)
    await db.commit()
    await db.refresh(db_session)
    return db_session

async def update_session(
    db: AsyncSession, 
    session_id: UUID, 
    session_in: SessionUpdate
) -> Optional[Session]:
    """Update a session."""
    db_session = await get_session(db, session_id)
    if not db_session:
        return None
    
    update_data = session_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_session, field, value)
    
    await db.commit()
    await db.refresh(db_session)
    return db_session

async def delete_session(db: AsyncSession, session_id: UUID) -> bool:
    """Delete a session."""
    result = await db.execute(delete(Session).where(Session.id == session_id))
    await db.commit()
    return result.rowcount > 0
