"""
Script: create_admin.py
Purpose: Create the first admin user in the database.
Usage:
    run:
    docker exec -it syntra_backend bash
    then:
    uv run python -m scripts.create_admin
    from backend directory

Requirements:
- Database must be running and migrated
- .env file must exist in project root
"""

import asyncio
import sys
import os
from pathlib import Path
from dotenv import load_dotenv

# ----------------------------------------------------------------------
# 🧩 1. Setup import paths and environment
# ----------------------------------------------------------------------
# ----------------------------------------------------------------------
# 🧩 1. Setup import paths and environment
# ----------------------------------------------------------------------
BACKEND_DIR = Path(__file__).resolve().parents[1]   # backend/
SRC_DIR = BACKEND_DIR / "src"

# Add backend directory to sys.path so "src" is importable
if str(BACKEND_DIR) not in sys.path:
    sys.path.append(str(BACKEND_DIR))

# ✅ Load .env from backend directory
env_path = BACKEND_DIR / ".env"
if env_path.exists():
    load_dotenv(env_path)
    print(f"✅ Loaded environment from: {env_path}")
else:
    print(f"⚠️  Warning: .env not found at {env_path}")

# ----------------------------------------------------------------------
# 🧠 Import project modules AFTER loading env
# ----------------------------------------------------------------------
from src.database import AsyncSessionLocal
from src.models.user import User, UserRole
from src.core.security import hash_password
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
# ----------------------------------------------------------------------
# 🔐 3. Create Admin Function
# ----------------------------------------------------------------------
async def create_admin_user():
    print("\n" + "=" * 60)
    print("  🔐 SYNTRA ADMIN USER CREATION")
    print("=" * 60 + "\n")

    email = input("Email address: ").strip()
    if not email or "@" not in email:
        print("❌ Invalid email address")
        return

    username = input("Username: ").strip()
    if not username or len(username) < 3:
        print("❌ Username must be at least 3 characters")
        return

    password = input("Password (min 8 characters): ").strip()
    if not password or len(password) < 8:
        print("❌ Password must be at least 8 characters")
        return

    confirm = input("Confirm password: ").strip()
    if confirm != password:
        print("❌ Passwords do not match")
        return

    print("\nCreating admin user:")
    print(f"  Email: {email}")
    print(f"  Username: {username}")
    print(f"  Role: ADMIN")
    print(f"  Verified: True")
    if input("\nProceed? (y/n): ").strip().lower() != "y":
        print("❌ Cancelled.")
        return

    # ------------------------------------------------------------------
    # 🧩 Database logic
    # ------------------------------------------------------------------
    async with AsyncSessionLocal() as db:
        try:
            # Check existing email
            result = await db.execute(select(User).where(User.email == email))
            if result.scalar_one_or_none():
                print(f"\n⚠️  User with email {email} already exists.")
                return

            # Check existing username
            result = await db.execute(select(User).where(User.username == username))
            if result.scalar_one_or_none():
                print(f"\n⚠️  Username '{username}' already taken.")
                return

            # Create admin
            new_user = User(
                email=email,
                username=username,
                hashed_password=hash_password(password),
                role=UserRole.ADMIN,
                is_active=True,
                is_verified=True,
            )
            db.add(new_user)
            await db.commit()
            await db.refresh(new_user)

            print("\n✅ ADMIN USER CREATED SUCCESSFULLY!")
            print("=" * 60)
            print(f"ID: {new_user.id}")
            print(f"Email: {new_user.email}")
            print(f"Username: {new_user.username}")
            print(f"Role: {new_user.role.value}")
            print(f"Verified: {new_user.is_verified}")
            print(f"Created: {new_user.created_at}")
            print("=" * 60)

        except Exception as e:
            await db.rollback()
            print(f"\n❌ Error creating admin user: {e}")
            import traceback
            traceback.print_exc()


# ----------------------------------------------------------------------
# 📋 4. List Existing Admins
# ----------------------------------------------------------------------
async def list_admins():
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(User).where(User.role == UserRole.ADMIN))
        admins = result.scalars().all()
        print("\n" + "=" * 60)
        print("  📋 EXISTING ADMIN USERS")
        print("=" * 60 + "\n")

        if not admins:
            print("No admin users found.\n")
        else:
            for a in admins:
                print(f"• {a.email} (@{a.username}) — Verified: {a.is_verified}, Active: {a.is_active}")
            print()


# ----------------------------------------------------------------------
# 🚀 5. Entry Point
# ----------------------------------------------------------------------
async def main():
    print("\n" + "=" * 60)
    print("  🧭 SYNTRA ADMIN SCRIPT")
    print("=" * 60 + "\n")

    await list_admins()

    if input("Create new admin user? (y/n): ").strip().lower() == "y":
        await create_admin_user()
    else:
        print("\n❌ Cancelled.\n")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n❌ Cancelled by user.\n")
