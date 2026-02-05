"""
Network model for Syntra platform.

Represents a network of nodes (threads and tools) within a session.
"""

from sqlalchemy import String, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime, timezone
from typing import List, TYPE_CHECKING, Optional
import uuid

from src.database import Base

if TYPE_CHECKING:
    from src.models.session import Session
    from src.models.thread import Thread
    from src.models.tool import Tool

class Network(Base):
    __tablename__ = "networks"
    
    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Unique network identifier"
    )
    
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Network name"
    )
    
    description: Mapped[Optional[str]] = mapped_column(
        String(500),
        nullable=True,
        comment="Network description"
    )
    
    viewport_zoom: Mapped[Optional[float]] = mapped_column(
        nullable=True,
        comment="Canvas zoom level"
    )
    
    viewport_x: Mapped[Optional[float]] = mapped_column(
        nullable=True,
        comment="Canvas pan X position"
    )
    
    viewport_y: Mapped[Optional[float]] = mapped_column(
        nullable=True,
        comment="Canvas pan Y position"
    )
    
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("sessions.id", ondelete="CASCADE"),
        nullable=False,
        comment="Parent session ID"
    )
    
    created_at: Mapped[datetime] = mapped_column(  
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    
    # Relationships
    session: Mapped["Session"] = relationship(back_populates="networks")
    threads: Mapped[List["Thread"]] = relationship(
        back_populates="network",
        cascade="all, delete-orphan"
    )
    tools: Mapped[List["Tool"]] = relationship(
        back_populates="network",
        cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Network(id={self.id}, name={self.name})>"
