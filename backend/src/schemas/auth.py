"""
Pydantic schemas for authentication operations with HttpOnly cookies.

Updated to support cookie-based refresh token authentication.
"""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional


class LoginRequest(BaseModel):
    """Request schema for user login (OAuth2 compatible)."""
    username: str = Field(..., description="Email address or username")
    password: str = Field(..., min_length=8, description="User's password")


class TokenResponse(BaseModel):
    """
    Response schema for successful authentication.
    
    NOTE: refresh_token is now set as HttpOnly cookie, not in response body.
    """
    access_token: str = Field(..., description="JWT access token (short-lived)")
    token_type: str = Field(default="bearer", description="Token type (always 'bearer')")
    expires_in: int = Field(..., description="Access token expiry time in seconds")
    # refresh_token removed - now sent as HttpOnly cookie


class RefreshTokenRequest(BaseModel):
    """
    Request schema for refreshing access token.
    
    NOTE: refresh_token is now read from HttpOnly cookie, not request body.
    This model is kept for documentation but token comes from cookie.
    """
    pass  # Token extracted from cookie in endpoint


class AccessTokenResponse(BaseModel):
    """Response schema for token refresh (only returns new access token)."""
    access_token: str = Field(..., description="New JWT access token")
    token_type: str = Field(default="bearer", description="Token type (always 'bearer')")
    expires_in: int = Field(..., description="Access token expiry time in seconds")


class PasswordChangeRequest(BaseModel):
    """Request schema for changing user password."""
    current_password: str = Field(..., min_length=8, description="Current password")
    new_password: str = Field(..., min_length=8, description="New password (min 8 characters)")


class PasswordResetRequest(BaseModel):
    """Request schema for initiating password reset."""
    email: EmailStr = Field(..., description="User's registered email address")


class PasswordResetConfirm(BaseModel):
    """Request schema for confirming password reset with token."""
    token: str = Field(..., description="Password reset token from email")
    new_password: str = Field(..., min_length=8, description="New password (min 8 characters)")


class EmailVerificationRequest(BaseModel):
    """Request schema for email verification."""
    token: str = Field(..., description="Email verification token")


class LogoutRequest(BaseModel):
    """
    Request schema for logout.
    
    NOTE: refresh_token is now read from HttpOnly cookie, not request body.
    """
    pass  # Token extracted from cookie in endpoint


class MessageResponse(BaseModel):
    """Generic message response."""
    message: str = Field(..., description="Status message")


class ForgotPasswordRequest(BaseModel):
    """Request password reset email."""
    email: EmailStr = Field(..., description="Email address")


class ResetPasswordRequest(BaseModel):
    """Reset password with token."""
    token: str = Field(..., description="Password reset token from email")
    new_password: str = Field(..., min_length=8, description="New password")