"""
Script to create and automatically verify a test user for integration testing.

Usage:
    python -m backend.scripts.create_verified_test_user
"""

import asyncio
import sys
import os
from pathlib import Path
from dotenv import load_dotenv

# Add backend directory to sys.path
BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.append(str(BACKEND_DIR))

# Load environment
env_path = BACKEND_DIR / ".env"
if env_path.exists():
    load_dotenv(env_path)

from src.database import AsyncSessionLocal
from src.models.user import User, UserRole
from src.core.security import hash_password
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import uuid
import datetime


async def create_verified_test_user():
    """Create a pre-verified test user for integration testing."""
    print("\n" + "="*60)
    print("  🧪 CREATE VERIFIED TEST USER FOR INTEGRATION TESTS")
    print("="*60 + "\n")

    timestamp = int(datetime.datetime.now().timestamp())
    test_user_data = {
        "email": f"integration_test_{timestamp}@example.com",
        "username": f"testuser_{timestamp}",
        "password": "TestPass123!",
        "is_verified": True,
        "is_active": True
    }

    print("Creating verified test user:")
    print(f"  Email: {test_user_data['email']}")
    print(f"  Username: {test_user_data['username']}")
    print(f"  Password: {test_user_data['password']}")
    print(f"  Verified: {test_user_data['is_verified']}")

    async with AsyncSessionLocal() as db:
        try:
            # Check if user already exists
            result = await db.execute(select(User).where(User.email == test_user_data["email"]))
            if result.scalar_one_or_none():
                print(f"⚠️  User with email {test_user_data['email']} already exists.")
                return test_user_data

            # Create verified user
            new_user = User(
                id=str(uuid.uuid4()),
                email=test_user_data["email"],
                username=test_user_data["username"],
                hashed_password=hash_password(test_user_data["password"]),
                role=UserRole.USER,
                is_active=test_user_data["is_active"],
                is_verified=test_user_data["is_verified"],
                created_at=datetime.datetime.now(datetime.timezone.utc),
                updated_at=datetime.datetime.now(datetime.timezone.utc)
            )
            
            db.add(new_user)
            await db.commit()
            await db.refresh(new_user)

            print("\n✅ VERIFIED TEST USER CREATED SUCCESSFULLY!")
            print("="*60)
            print(f"Email: {test_user_data['email']}")
            print(f"Username: {test_user_data['username']}")
            print(f"Password: {test_user_data['password']}")
            print(f"ID: {new_user.id}")
            print(f"Verified: {new_user.is_verified}")
            print("="*60)
            print("\nUse these credentials for integration testing.")

            return test_user_data

        except Exception as e:
            await db.rollback()
            print(f"\n❌ Error creating test user: {e}")
            import traceback
            traceback.print_exc()
            return None


async def main():
    """Main function."""
    user_data = await create_verified_test_user()
    
    if user_data:
        print(f"\n📋 Test user credentials:")
        print(f"   Email: {user_data['email']}")
        print(f"   Password: {user_data['password']}")
        print(f"\nRun tests with:")
        print(f'   python backend/tests/integration/test_httponly_cookie_auth.py --use-existing "{user_data["email"]}:{user_data["password"]}"')
    else:
        print("\n❌ Failed to create test user")


if __name__ == "__main__":
    asyncio.run(main())