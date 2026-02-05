"""
Rate limiting middleware for authentication endpoints.

Protects against brute force attacks on login and registration.
"""

from fastapi import Request, HTTPException, status
from datetime import datetime, timedelta, timezone
from typing import Dict, Tuple
import asyncio

class RateLimiter:
    """
    Simple in-memory rate limiter.
    
    For production, use Redis-based solution like fastapi-limiter.
    """
    
    def __init__(
        self,
        max_requests: int = 5,
        window_seconds: int = 60
    ):
        """
        Initialize rate limiter.
        
        Args:
            max_requests: Maximum requests allowed in window
            window_seconds: Time window in seconds
        """
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests: Dict[str, list[datetime]] = {}
        self._cleanup_task = None
    
    def _get_client_id(self, request: Request) -> str:
        """Get unique client identifier from request."""
        # Use IP address as identifier
        client_ip = request.client.host if request.client else "unknown"
        # Optionally combine with user agent for stricter limiting
        # user_agent = request.headers.get("user-agent", "")
        # return f"{client_ip}:{user_agent}"
        return client_ip
    
    def _cleanup_old_requests(self):
        """Remove expired request timestamps."""
        cutoff = datetime.now(timezone.utc) - timedelta(seconds=self.window_seconds)
        for client_id in list(self.requests.keys()):
            self.requests[client_id] = [
                ts for ts in self.requests[client_id]
                if ts > cutoff
            ]
            if not self.requests[client_id]:
                del self.requests[client_id]
    
    async def check_rate_limit(self, request: Request) -> Tuple[bool, int]:
        """
        Check if request should be rate limited.
        
        Args:
            request: FastAPI request object
            
        Returns:
            Tuple of (is_allowed, remaining_requests)
            
        Raises:
            HTTPException: 429 if rate limit exceeded
        """
        client_id = self._get_client_id(request)
        now = datetime.now(timezone.utc)
        
        # Initialize or get request history
        if client_id not in self.requests:
            self.requests[client_id] = []
        
        # Remove old requests
        cutoff = now - timedelta(seconds=self.window_seconds)
        self.requests[client_id] = [
            ts for ts in self.requests[client_id]
            if ts > cutoff
        ]
        
        # Check limit
        current_requests = len(self.requests[client_id])
        remaining = self.max_requests - current_requests
        
        if current_requests >= self.max_requests:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Rate limit exceeded. Try again in {self.window_seconds} seconds.",
                headers={
                    "X-RateLimit-Limit": str(self.max_requests),
                    "X-RateLimit-Remaining": "0",
                    "X-RateLimit-Reset": str(int((cutoff + timedelta(seconds=self.window_seconds)).timestamp())),
                    "Retry-After": str(self.window_seconds)
                }
            )
        
        # Record this request
        self.requests[client_id].append(now)
        
        # Periodic cleanup (every 100 requests)
        if len(self.requests) % 100 == 0:
            self._cleanup_old_requests()
        
        return True, remaining


# Global rate limiters for different endpoints
login_rate_limiter = RateLimiter(max_requests=5, window_seconds=300)  # 5 per 5 minutes
register_rate_limiter = RateLimiter(max_requests=3, window_seconds=3600)  # 3 per hour
password_reset_limiter = RateLimiter(max_requests=3, window_seconds=3600)  # 3 per hour


async def rate_limit_login(request: Request):
    """Dependency for login rate limiting."""
    await login_rate_limiter.check_rate_limit(request)


async def rate_limit_register(request: Request):
    """Dependency for registration rate limiting."""
    await register_rate_limiter.check_rate_limit(request)


async def rate_limit_password_reset(request: Request):
    """Dependency for password reset rate limiting."""
    await password_reset_limiter.check_rate_limit(request)