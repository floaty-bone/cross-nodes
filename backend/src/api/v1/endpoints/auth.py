"""
Authentication API endpoints with HttpOnly refresh token cookies.

Updated to use secure cookie-based refresh token storage instead of response body.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Request, Response
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from src.database import get_db
from src.schemas.auth import (
    TokenResponse,
    AccessTokenResponse,
    MessageResponse,
    PasswordChangeRequest,
    EmailVerificationRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest,
)
from src.schemas.user import UserCreate, UserPublic
from src.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    verify_token_type,
    hash_password,
    verify_verification_token
)
from src.core.cookies import (
    set_refresh_token_cookie,
    clear_refresh_token_cookie,
    get_refresh_token_from_cookie
)
from src.core.email import email_service
from src.core.oauth import oauth, google_oauth_service
from src.crud import user as user_crud
from src.crud import refresh_token as token_crud
from src.api.dependencies.auth import get_current_active_user
from src.models.user import User
from src.config import settings


router = APIRouter(prefix="/auth", tags=["authentication"])


# ============================================
# TRADITIONAL EMAIL/PASSWORD AUTHENTICATION
# ============================================

@router.post(
    "/register",
    response_model=UserPublic,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user"
)
async def register(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
) -> UserPublic:
    """
    Register a new user account with email/password.
    
    **Email verification required before full access.**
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
    
    # Create user (unverified by default)
    user = await user_crud.create_user(db, user_data)
    
    # Send verification email
    email_sent = email_service.send_verification_email(
        to_email=user.email,
        username=user.username,
        user_id=user.id
    )
    
    if not email_sent:
        print(f"⚠️ Failed to send verification email to {user.email}")
    
    return UserPublic.model_validate(user)


@router.post(
    "/verify-email",
    response_model=MessageResponse,
    summary="Verify email address"
)
async def verify_email(
    verification_data: EmailVerificationRequest,
    db: AsyncSession = Depends(get_db)
) -> MessageResponse:
    """
    Verify user's email address using token from email.
    
    **Token valid for 24 hours.**
    """
    user_id = verify_verification_token(verification_data.token)
    
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired verification token"
        )
    
    user = await user_crud.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    if user.is_verified:
        return MessageResponse(message="Email already verified")
    
    user.is_verified = True
    await db.commit()
    
    return MessageResponse(message="Email verified successfully! You can now access all features.")


@router.post(
    "/resend-verification",
    response_model=MessageResponse,
    summary="Resend verification email"
)
async def resend_verification(
    email: str,
    db: AsyncSession = Depends(get_db)
) -> MessageResponse:
    """Resend verification email to user."""
    user = await user_crud.get_user_by_email(db, email)
    
    if not user:
        return MessageResponse(message="If the email exists, a verification link has been sent.")
    
    if user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already verified"
        )
    
    email_sent = email_service.send_verification_email(
        to_email=user.email,
        username=user.username,
        user_id=user.id
    )
    
    if not email_sent:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send verification email"
        )
    
    return MessageResponse(message="Verification email sent. Please check your inbox.")


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Login and get access tokens"
)
async def login(
    request: Request,
    response: Response,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
) -> TokenResponse:
    """
    Authenticate user and return access token.
    
    **Refresh token is set as HttpOnly cookie (not in response body).**
    
    **OAuth2 Compatible:**
    - username: Email address or username
    - password: User's password
    
    **Returns:**
    - access_token: Short-lived JWT for API requests (30 min)
    - **Cookie**: refresh_token (HttpOnly, 7 days)
    """
    # Try to authenticate with email first, then username
    user = await user_crud.get_user_by_email(db, form_data.username)
    if not user:
        user = await user_crud.get_user_by_username(db, form_data.username)
    
    # Check if user exists and has password (not OAuth user)
    if not user or not user.hashed_password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email/username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Verify password
    if not user_crud.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email/username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated"
        )
    
    # Check if email is verified
    if not user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Email not verified. Please check your inbox for the verification link."
        )
    
    # Create tokens
    access_token = create_access_token(data={"sub": user.id})
    refresh_token_str = create_refresh_token(data={"sub": user.id})
    
    # Store refresh token in database
    user_agent = request.headers.get("user-agent")
    client_ip = request.client.host if request.client else None
    
    await token_crud.create_refresh_token(
        db,
        user_id=user.id,
        token=refresh_token_str,
        user_agent=user_agent,
        ip_address=client_ip
    )
    
    # ✅ Set refresh token as HttpOnly cookie
    set_refresh_token_cookie(response, refresh_token_str)
    
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


# ============================================
# GOOGLE OAUTH AUTHENTICATION
# ============================================

@router.get(
    "/google/login",
    summary="Initiate Google OAuth login"
)
async def google_login(request: Request):
    """Redirect user to Google OAuth consent screen."""
    redirect_uri = settings.GOOGLE_REDIRECT_URI
    return await oauth.google.authorize_redirect(request, redirect_uri)


@router.get(
    "/google/callback",
    summary="Google OAuth callback handler"
)
async def google_callback(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db)
):
    """Handle Google OAuth callback and create/login user."""
    try:
        # Get access token from Google
        token = await oauth.google.authorize_access_token(request)
        
        # Get user info from Google
        google_user = await google_oauth_service.get_user_info(token['access_token'])
        
        if not google_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to fetch user information from Google"
            )
        
        # Extract user data
        user_data = google_oauth_service.extract_user_data(google_user)
        email = user_data["email"]
        google_id = user_data["google_id"]
        
        # Check if user exists by Google ID
        result = await db.execute(
            select(User).where(User.google_id == google_id)
        )
        user = result.scalar_one_or_none()
        
        if not user:
            # Check if email already exists (registered via email/password)
            user = await user_crud.get_user_by_email(db, email)
            
            if user:
                # Link Google account to existing user
                user.google_id = google_id
                user.profile_picture = user_data.get("picture")
                user.is_verified = True  # Google email is verified
                await db.commit()
            else:
                # Create new user from Google data
                username = user_data["username"]
                
                # Ensure username is unique
                base_username = username
                counter = 1
                while await user_crud.get_user_by_username(db, username):
                    username = f"{base_username}{counter}"
                    counter += 1
                
                user = User(
                    email=email,
                    username=username,
                    google_id=google_id,
                    profile_picture=user_data.get("picture"),
                    is_verified=True,  # Google email is verified
                    is_active=True
                )
                db.add(user)
                await db.commit()
                await db.refresh(user)
        
        # Create tokens
        access_token = create_access_token(data={"sub": user.id})
        refresh_token_str = create_refresh_token(data={"sub": user.id})
        
        # Store refresh token
        user_agent = request.headers.get("user-agent")
        client_ip = request.client.host if request.client else None
        
        await token_crud.create_refresh_token(
            db,
            user_id=user.id,
            token=refresh_token_str,
            user_agent=user_agent,
            ip_address=client_ip
        )
        
        # ✅ Set refresh token as HttpOnly cookie
        set_refresh_token_cookie(response, refresh_token_str)
        
        # Redirect to frontend with only access token in URL
        redirect_url = f"{settings.FRONTEND_URL}/auth/callback?access_token={access_token}"
        return RedirectResponse(url=redirect_url)
        
    except Exception as e:
        print(f"Google OAuth error: {e}")
        error_url = f"{settings.FRONTEND_URL}/auth/error?message=Authentication failed"
        return RedirectResponse(url=error_url)


# ============================================
# TOKEN MANAGEMENT
# ============================================

@router.post(
    "/refresh",
    response_model=AccessTokenResponse,
    summary="Refresh access token"
)
async def refresh_access_token(
    request: Request,
    db: AsyncSession = Depends(get_db)
) -> AccessTokenResponse:
    """
    Get a new access token using refresh token from HttpOnly cookie.
    
    **Refresh token is read from secure HttpOnly cookie.**
    """
    # ✅ Extract refresh token from cookie
    refresh_token = get_refresh_token_from_cookie(request)
    
    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token not found. Please login again."
        )
    
    # Decode refresh token
    payload = decode_token(refresh_token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )
    
    # Verify token type
    if not verify_token_type(payload, "refresh"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type"
        )
    
    # Validate refresh token in database
    db_token = await token_crud.validate_refresh_token(db, refresh_token)
    if not db_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token is invalid, expired, or revoked"
        )
    
    # Get user
    user = await user_crud.get_user_by_id(db, db_token.user_id)
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )
    
    # Create new access token
    access_token = create_access_token(data={"sub": user.id})
    
    return AccessTokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


@router.post(
    "/logout",
    response_model=MessageResponse,
    summary="Logout and revoke refresh token"
)
async def logout(
    request: Request,
    response: Response,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> MessageResponse:
    """
    Logout by revoking refresh token and clearing cookie.
    
    **Refresh token is read from HttpOnly cookie.**
    """
    # ✅ Extract refresh token from cookie
    refresh_token = get_refresh_token_from_cookie(request)
    
    if refresh_token:
        # Revoke token in database
        await token_crud.revoke_refresh_token(db, refresh_token)
    
    # ✅ Clear refresh token cookie
    clear_refresh_token_cookie(response)
    
    return MessageResponse(message="Successfully logged out")


@router.post(
    "/logout-all",
    response_model=MessageResponse,
    summary="Logout from all devices"
)
async def logout_all_devices(
    response: Response,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> MessageResponse:
    """Revoke all refresh tokens for the current user."""
    count = await token_crud.revoke_all_user_tokens(db, current_user.id)
    
    # ✅ Clear cookie on this device
    clear_refresh_token_cookie(response)
    
    return MessageResponse(
        message=f"Successfully logged out from {count} device(s)"
    )


# ============================================
# PASSWORD MANAGEMENT
# ============================================

@router.post(
    "/change-password",
    response_model=MessageResponse,
    summary="Change user password"
)
async def change_password(
    password_data: PasswordChangeRequest,
    response: Response,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> MessageResponse:
    """Change the current user's password."""
    # Check if user has a password (not OAuth user)
    if not current_user.hashed_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot change password for OAuth accounts. Use 'Forgot Password' to set a password."
        )
    
    # Verify current password
    if not user_crud.verify_password(
        password_data.current_password,
        current_user.hashed_password
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Current password is incorrect"
        )
    
    # Update password
    current_user.hashed_password = hash_password(password_data.new_password)
    await db.commit()
    
    # Revoke all refresh tokens (force re-login on all devices)
    await token_crud.revoke_all_user_tokens(db, current_user.id)
    
    # ✅ Clear cookie
    clear_refresh_token_cookie(response)
    
    return MessageResponse(
        message="Password changed successfully. Please login again on all devices."
    )


@router.post(
    "/forgot-password",
    response_model=MessageResponse,
    summary="Request password reset"
)
async def forgot_password(
    request_data: ForgotPasswordRequest,
    db: AsyncSession = Depends(get_db)
) -> MessageResponse:
    """Send password reset link to user's email."""
    user = await user_crud.get_user_by_email(db, request_data.email)
    
    if user and user.is_active:
        email_sent = email_service.send_password_reset_email(
            to_email=user.email,
            username=user.username,
            user_id=user.id
        )
        
        if not email_sent:
            print(f"⚠️ Failed to send password reset email to {user.email}")
    
    return MessageResponse(
        message="If the email exists, a password reset link has been sent."
    )


@router.post(
    "/reset-password",
    response_model=MessageResponse,
    summary="Reset password with token"
)
async def reset_password(
    reset_data: ResetPasswordRequest,
    response: Response,
    db: AsyncSession = Depends(get_db)
) -> MessageResponse:
    """Reset user's password using token from email."""
    user_id = verify_verification_token(reset_data.token)
    
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token"
        )
    
    user = await user_crud.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated"
        )
    
    # Update password
    user.hashed_password = hash_password(reset_data.new_password)
    await db.commit()
    
    # Revoke all refresh tokens
    await token_crud.revoke_all_user_tokens(db, user.id)
    
    return MessageResponse(
        message="Password reset successfully. Please login with your new password."
    )


@router.get(
    "/me",
    response_model=UserPublic,
    summary="Get current user profile"
)
async def get_current_user_profile(
    current_user: User = Depends(get_current_active_user)
) -> UserPublic:
    """Retrieve the authenticated user's profile."""
    return UserPublic.model_validate(current_user)


@router.get(
    "/sessions",
    summary="List active sessions"
)
async def list_active_sessions(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """List all active sessions (refresh tokens) for the current user."""
    count = await token_crud.get_user_active_tokens_count(db, current_user.id)
    
    return {
        "active_sessions": count,
        "message": f"You have {count} active session(s)"
    }


