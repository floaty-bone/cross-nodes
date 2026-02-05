"""
Tool model for Syntra platform.

Represents a tool that can be connected to threads/agents.
"""

from sqlalchemy import String, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime, timezone
from typing import TYPE_CHECKING, Optional
import uuid

from src.database import Base

if TYPE_CHECKING:
    from src.models.thread import Thread
    from src.models.network import Network

class Tool(Base):
    __tablename__ = "tools"
    
    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Unique tool identifier"
    )
    
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Tool name"
    )
    
    description: Mapped[Optional[str]] = mapped_column(
        String(500),
        nullable=True,
        comment="Tool description"
    )
    
    tool_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="Type of tool (e.g., 'api', 'function', 'database')"
    )
    
    configuration: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Tool configuration as JSON string"
    )
    
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        comment="Whether the tool is active"
    )
    
    position_x: Mapped[Optional[float]] = mapped_column(
        nullable=True,
        comment="X coordinate on canvas"
    )
    
    position_y: Mapped[Optional[float]] = mapped_column(
        nullable=True,
        comment="Y coordinate on canvas"
    )
    
    network_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("networks.id", ondelete="CASCADE"),
        nullable=False,
        comment="Parent network ID"
    )
    
    thread_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("threads.id", ondelete="SET NULL"),
        nullable=True,
        comment="Parent thread ID (optional - null if not connected)"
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
    network: Mapped["Network"] = relationship(back_populates="tools")
    thread: Mapped[Optional["Thread"]] = relationship(back_populates="tools")

    def __repr__(self) -> str:
        return f"<Tool(id={self.id}, name={self.name}, type={self.tool_type})>"
