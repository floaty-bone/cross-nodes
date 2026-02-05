"""
Example async unit test for CRUD operations.

Install: pip install pytest-asyncio
"""

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from src.database import Base
from src.crud import user as user_crud
from src.schemas.user import UserCreate


# Test database URL (use a separate test database!)
TEST_DATABASE_URL = "postgresql+asyncpg://user:pass@localhost/syntra_test"

# Create test engine
test_engine = create_async_engine(TEST_DATABASE_URL, echo=True)

# Create test session factory
TestAsyncSession = sessionmaker(
    test_engine,
    class_=AsyncSession,
    expire_on_commit=False
)


@pytest_asyncio.fixture
async def db_session():
    """Provide a transactional database session for each test."""
    # Create tables
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Create session
    async with TestAsyncSession() as session:
        yield session
        await session.rollback()  # Rollback after test
    
    # Drop tables
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.mark.asyncio
async def test_create_user(db_session: AsyncSession):
    """Test user creation."""
    user_data = UserCreate(
        email="test@example.com",
        username="testuser",
        password="SecurePass123!"
    )
    
    user = await user_crud.create_user(db_session, user_data)
    
    assert user.id is not None
    assert user.email == "test@example.com"
    assert user.username == "testuser"
    assert user.is_active is True
    assert user.is_verified is False


@pytest.mark.asyncio
async def test_get_user_by_email(db_session: AsyncSession):
    """Test retrieving user by email."""
    # Create user
    user_data = UserCreate(
        email="test@example.com",
        username="testuser",
        password="SecurePass123!"
    )
    created_user = await user_crud.create_user(db_session, user_data)
    
    # Retrieve user
    found_user = await user_crud.get_user_by_email(db_session, "test@example.com")
    
    assert found_user is not None
    assert found_user.id == created_user.id
    assert found_user.email == "test@example.com"


@pytest.mark.asyncio
async def test_user_not_found(db_session: AsyncSession):
    """Test retrieving non-existent user."""
    user = await user_crud.get_user_by_email(db_session, "nonexistent@example.com")
    assert user is None