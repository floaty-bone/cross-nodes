"""
Cookie management utilities for secure HttpOnly refresh tokens.

Handles setting and clearing refresh token cookies with proper security flags.
"""

from fastapi import Response, Request
from datetime import timedelta
from typing import Optional

from src.config import settings


# Cookie configuration constants
REFRESH_TOKEN_COOKIE_NAME = "refresh_token"
COOKIE_MAX_AGE = settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60  # Convert days to seconds


def set_refresh_token_cookie(
    response: Response,
    refresh_token: str,
    max_age: Optional[int] = None
) -> None:
    """
    Set refresh token as secure HttpOnly cookie.
    
    Args:
        response: FastAPI Response object
        refresh_token: JWT refresh token string
        max_age: Cookie max age in seconds (default: from settings)
    
    Security flags:
        - httponly=True: Prevents JavaScript access (XSS protection)
        - secure=True: Only sent over HTTPS (production)
        - samesite="lax": CSRF protection (allows top-level navigation)
        - max_age: Cookie expiration time
    """
    if max_age is None:
        max_age = COOKIE_MAX_AGE
    
    # Determine if we're in production (use secure cookies)
    is_production = settings.APP_ENV == "production"
    
    response.set_cookie(
        key=REFRESH_TOKEN_COOKIE_NAME,
        value=refresh_token,
        max_age=max_age,
        httponly=True,  # ✅ Critical: Prevents XSS attacks
        secure=is_production,  # ✅ HTTPS only in production
        samesite="lax",  # ✅ CSRF protection
        domain=None,  # Uses request domain
        path="/",  # Available for all paths
    )


def clear_refresh_token_cookie(response: Response) -> None:
    """
    Clear refresh token cookie (used for logout).
    
    Args:
        response: FastAPI Response object
    """
    response.delete_cookie(
        key=REFRESH_TOKEN_COOKIE_NAME,
        httponly=True,
        secure=settings.APP_ENV == "production",
        samesite="lax",
        path="/"
    )


def get_refresh_token_from_cookie(request: Request) -> Optional[str]:
    """
    Extract refresh token from request cookies.
    
    Args:
        request: FastAPI Request object
        
    Returns:
        Refresh token string if present, None otherwise
    """
    return request.cookies.get(REFRESH_TOKEN_COOKIE_NAME)


def has_refresh_token_cookie(request: Request) -> bool:
    """
    Check if request has refresh token cookie.
    
    Args:
        request: FastAPI Request object
        
    Returns:
        True if cookie exists, False otherwise
    """
    return REFRESH_TOKEN_COOKIE_NAME in request.cookies