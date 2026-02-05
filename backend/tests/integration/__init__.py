"""
Integration tests package for Syntra backend.

This package contains comprehensive integration tests for:
- HttpOnly Cookie Authentication
- Email verification flows  
- Google OAuth integration
- Admin user management
- Security validations
"""

__all__ = [
    "test_httponly_cookie_auth",
    "test_cookie_security", 
    "test_verification_oauth",
    "admin_endpoints_test",
    "test_authentification"
]