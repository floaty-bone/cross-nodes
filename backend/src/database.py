"""
Async Database configuration for Syntra.

Uses SQLAlchemy 2.0+ async engine and sessions.
"""

from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession,
    async_sessionmaker
)
from sqlalchemy.ext.declarative import declarative_base
from typing import AsyncGenerator

from src.config import settings

# Convert sync DATABASE_URL to async
# PostgreSQL: postgresql:// -> postgresql+asyncpg://
# Ensure your DATABASE_URL uses the async driver
ASYNC_DATABASE_URL = settings.DATABASE_URL.replace(
    "postgresql://", 
    "postgresql+asyncpg://"
)

# Create async engine
engine = create_async_engine(
    ASYNC_DATABASE_URL,
    pool_pre_ping=True,      # Verify connections before using
    pool_size=10,            # Number of connections to maintain
    max_overflow=20,         # Max connections beyond pool_size
    echo=settings.DEBUG,     # Log SQL queries in debug mode
    future=True              # Use SQLAlchemy 2.0 style
)

# Create async session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,  # Prevent detached instance errors
    autocommit=False,
    autoflush=False
)

# Create Base class for models
Base = declarative_base()


# Async dependency for FastAPI routes
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Async database session dependency.
    Yields an async database session and ensures it's closed after use.
    
    Usage in FastAPI:
        @router.get("/users")
        async def get_users(db: AsyncSession = Depends(get_db)):
            ...
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


# Helper function for running migrations and scripts
async def get_db_session() -> AsyncSession:
    """
    Get a standalone async database session.
    Remember to close it manually!
    
    Usage:
        async with get_db_session() as db:
            result = await db.execute(...)
    """
    return AsyncSessionLocal()