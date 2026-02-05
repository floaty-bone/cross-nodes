"""
Refresh Token model for secure session management.
Stores refresh tokens with expiry and revocation capabilities.
"""

from sqlalchemy import String, DateTime, ForeignKey, Boolean, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, timedelta, timezone
from typing import TYPE_CHECKING
import uuid


from sqlalchemy.dialects.postgresql import UUID
from src.database import Base
from src.config import settings

if TYPE_CHECKING:
    from src.models.user import User


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"
    
    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Unique refresh token identifier (UUID)"
    )
    
    # Token Data
    token: Mapped[str] = mapped_column(
        String(500),
        unique=True,
        nullable=False,
        index=True,
        comment="JWT refresh token string"
    )
    
    # Foreign Key to User
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Owner of this refresh token"
    )
    
    # Token Metadata
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        index=True,
        comment="Token expiration timestamp (UTC)"
    )
    
    is_revoked: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        comment="Whether token has been revoked (logout/security breach)"
    )
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False,
        comment="Token creation timestamp (UTC)"
    )
    
    # Client Information (optional, for security tracking)
    user_agent: Mapped[str] = mapped_column(
        String(500),
        nullable=True,
        comment="User agent string from token creation"
    )
    
    ip_address: Mapped[str] = mapped_column(
        String(45),  # IPv6 max length
        nullable=True,
        comment="IP address from token creation"
    )
    
    # Relationships
    user: Mapped["User"] = relationship(
        "User",
        back_populates="refresh_tokens"
    )
    
    # Composite index for efficient queries
    __table_args__ = (
        Index('ix_refresh_tokens_user_active', 'user_id', 'is_revoked', 'expires_at'),
    )
    
    def is_valid(self) -> bool:
        """Check if token is valid (not expired and not revoked)."""
        return (
            not self.is_revoked 
            and self.expires_at > datetime.now(timezone.utc)
        )
    
    def __repr__(self) -> str:
        return f"<RefreshToken(id={self.id}, user_id={self.user_id}, expires={self.expires_at})>"