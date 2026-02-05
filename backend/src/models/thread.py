"""
Thread and ScheduledTask models for Syntra platform.

Represents a thread node (agent brain) and its scheduled tasks.
"""

from sqlalchemy import String, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime, timezone
from typing import List, TYPE_CHECKING, Optional, Dict, Any
import uuid

from src.database import Base

if TYPE_CHECKING:
    from src.models.network import Network
    from src.models.tool import Tool

class Thread(Base):
    __tablename__ = "threads"
    
    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Unique thread identifier"
    )
    
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Thread name"
    )
    
    description: Mapped[Optional[str]] = mapped_column(
        String(500),
        nullable=True,
        comment="Thread description"
    )
    
    instructions: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Global instruction or role description"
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
    network: Mapped["Network"] = relationship(back_populates="threads")
    scheduled_tasks: Mapped[List["ScheduledTask"]] = relationship(
        back_populates="thread",
        cascade="all, delete-orphan"
    )
    tools: Mapped[List["Tool"]] = relationship(
        back_populates="thread",
        cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Thread(id={self.id}, name={self.name})>"


class ScheduledTask(Base):
    __tablename__ = "scheduled_tasks"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Unique task identifier"
    )
    
    thread_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("threads.id", ondelete="CASCADE"),
        nullable=False,
        comment="Parent thread ID"
    )
    
    scheduled_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        comment="When the task should execute"
    )
    
    description: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
        comment="Task description"
    )
    
    recurrence: Mapped[Optional[Dict[str, Any]]] = mapped_column(
        JSON,
        nullable=True,
        comment="Recurrence configuration (frequency, interval, etc.)"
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
    thread: Mapped["Thread"] = relationship(back_populates="scheduled_tasks")
    
    def __repr__(self) -> str:
        return f"<ScheduledTask(id={self.id}, scheduled_at={self.scheduled_at})>"
