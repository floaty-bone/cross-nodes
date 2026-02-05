"""
Security utilities for authentication and authorization.

UPDATED: Fixed JWT token generation to ensure unique timestamps
"""

from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
from jose import JWTError, jwt
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadSignature
import bcrypt
import time  # ADD THIS IMPORT

from src.config import settings

# Email verification serializer
email_serializer = URLSafeTimedSerializer(settings.SECRET_KEY)

def hash_password(password: str) -> str:
    """
    Hash a plain text password using bcrypt.
    """
    password_bytes = password.encode('utf-8')[:72]
    salt = bcrypt.gensalt(rounds=settings.BCRYPT_ROUNDS)
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain text password against a hashed password.
    """
    try:
        plain_bytes = plain_password.encode('utf-8')[:72]
        hashed_bytes = hashed_password.encode('utf-8')
        return bcrypt.checkpw(plain_bytes, hashed_bytes)
    except Exception:
        return False

def create_access_token(
    data: Dict[str, Any],
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    Create a JWT access token with unique timestamp.
    
    FIX: Use time.time() for microsecond precision to ensure uniqueness
    """
    # Ensure all payload values are JSON-serializable (convert UUIDs to str)
    to_encode = data.copy()
    from uuid import UUID as _UUID
    for k, v in list(to_encode.items()):
        if isinstance(v, _UUID):
            to_encode[k] = str(v)
    
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    
    # Use high-precision timestamp to ensure uniqueness
    current_timestamp = time.time()
    issued_at = datetime.fromtimestamp(current_timestamp, timezone.utc)
    
    to_encode.update({
        "exp": expire,
        "iat": issued_at,  # Use precise timestamp
        "type": "access",
        "jti": str(current_timestamp)  # Add unique JWT ID
    })
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    return encoded_jwt

def create_refresh_token(
    data: Dict[str, Any],
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    Create a JWT refresh token with unique timestamp.
    
    FIX: Use time.time() for microsecond precision to ensure uniqueness
    """
    # Ensure all payload values are JSON-serializable (convert UUIDs to str)
    to_encode = data.copy()
    from uuid import UUID as _UUID
    for k, v in list(to_encode.items()):
        if isinstance(v, _UUID):
            to_encode[k] = str(v)
    
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )
    
    # Use high-precision timestamp to ensure uniqueness
    current_timestamp = time.time()
    issued_at = datetime.fromtimestamp(current_timestamp, timezone.utc)
    
    to_encode.update({
        "exp": expire,
        "iat": issued_at,  # Use precise timestamp
        "type": "refresh",
        "jti": str(current_timestamp)  # Add unique JWT ID
    })
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    return encoded_jwt


def decode_token(token: str) -> Optional[Dict[str, Any]]:
    """
    Decode and validate a JWT token.
    
    Args:
        token: JWT token string to decode
        
    Returns:
        Decoded token payload if valid, None otherwise
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        return payload
    except JWTError:
        return None


def verify_token_type(payload: Dict[str, Any], expected_type: str) -> bool:
    """
    Verify the token type matches expected type.
    
    Args:
        payload: Decoded JWT payload
        expected_type: Expected token type ('access' or 'refresh')
        
    Returns:
        True if token type matches, False otherwise
    """
    return payload.get("type") == expected_type

# ============================================
# Email Verification Token Functions
# ============================================

def create_verification_token(user_id: str, expires_hours: int = 24) -> str:
    """
    Create a time-limited email verification token.
    
    Args:
        user_id: User ID to encode in token
        expires_hours: Token expiration time in hours (default: 24)
        
    Returns:
        URL-safe verification token string
    """
    return email_serializer.dumps(user_id, salt="email-verification")


def verify_verification_token(token: str, max_age: int = 86400) -> Optional[str]:
    """
    Verify and decode an email verification token.
    
    Args:
        token: Verification token to decode
        max_age: Maximum age in seconds (default: 86400 = 24 hours)
        
    Returns:
        User ID if token is valid, None otherwise
    """
    try:
        user_id = email_serializer.loads(
            token,
            salt="email-verification",
            max_age=max_age
        )
        return user_id
    except (SignatureExpired, BadSignature):
        return None


def create_password_reset_token(user_id: str) -> str:
    """
    Create a time-limited password reset token.
    
    Args:
        user_id: User ID to encode in token
        
    Returns:
        URL-safe reset token string
    """
    return email_serializer.dumps(user_id, salt="password-reset")


def verify_password_reset_token(token: str, max_age: int = 3600) -> Optional[str]:
    """
    Verify and decode a password reset token.
    
    Args:
        token: Reset token to decode
        max_age: Maximum age in seconds (default: 3600 = 1 hour)
        
    Returns:
        User ID if token is valid, None otherwise
    """
    try:
        user_id = email_serializer.loads(
            token,
            salt="password-reset",
            max_age=max_age
        )
        return user_id
    except (SignatureExpired, BadSignature):
        return None