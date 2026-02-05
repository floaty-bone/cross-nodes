
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from datetime import datetime
from typing import Optional
from enum import Enum
from uuid import UUID


class UserRole(str, Enum):
    """User roles for access control."""
    ADMIN = "admin"
    USER = "user"


# --- Base Schema ---
class UserBase(BaseModel):
    """Base Pydantic model for User."""
    email: EmailStr = Field(..., description="User's email address (must be unique).")
    username: str = Field(..., min_length=3, max_length=100, description="User's display name (must be unique).")


# --- Schemas for API Operations ---

class UserCreate(UserBase):
    """Schema for creating a new user (registration)."""
    password: str = Field(..., min_length=8, description="User's plain text password.")
    role: UserRole = Field(default=UserRole.USER, description="User role (admin/user)")


class UserCreateByAdmin(UserBase):
    """Schema for admin creating a new user."""
    password: str = Field(..., min_length=8, description="User's plain text password.")
    role: UserRole = Field(default=UserRole.USER, description="User role (admin/user)")
    is_active: bool = Field(default=True, description="Whether user account is active")
    is_verified: bool = Field(default=False, description="Whether email is verified")


class UserUpdate(BaseModel):
    """Schema for updating an existing user's profile."""
    email: Optional[EmailStr] = Field(None, description="User's updated email address.")
    username: Optional[str] = Field(None, min_length=3, max_length=100, description="User's updated display name.")
    is_active: Optional[bool] = Field(None, description="Whether user account is active")
    is_verified: Optional[bool] = Field(None, description="Whether email is verified")
    role: Optional[UserRole] = Field(None, description="User role (admin/user)")
    profile_picture: Optional[str] = Field(None, description="Profile picture URL")


class UserPublic(UserBase):
    """Schema representing the public view of a user."""
    id: UUID = Field(..., description="Unique user identifier (UUID).")
    role: UserRole = Field(..., description="User role (admin/user)")
    is_active: bool = Field(True, description="Whether the user account is active.")
    is_verified: bool = Field(False, description="Whether the user's email has been verified.")
    google_id: Optional[str] = Field(None, description="Google OAuth ID (if linked)")
    profile_picture: Optional[str] = Field(None, description="Profile picture URL")
    created_at: datetime = Field(..., description="Account creation timestamp (UTC).")
    updated_at: datetime = Field(..., description="Last update timestamp (UTC).")
    
    model_config = ConfigDict(from_attributes=True)


class UserListResponse(BaseModel):
    """Response schema for paginated user list."""
    users: list[UserPublic]
    total: int
    page: int
    page_size: int
    
    
class UserInDB(UserPublic):
    """Schema representing a User as stored in the database."""
    hashed_password: Optional[str] = Field(None, description="Bcrypt hashed password (null for OAuth users).")
    
    model_config = ConfigDict(from_attributes=True)