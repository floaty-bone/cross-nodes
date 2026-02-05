from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from uuid import UUID
from datetime import datetime

# ScheduledTask Schemas
class ScheduledTaskBase(BaseModel):
    scheduled_at: datetime = Field(..., description="When the task should execute")
    description: str = Field(..., min_length=1, max_length=500, description="Task description")
    recurrence: Optional[Dict[str, Any]] = Field(None, description="Recurrence configuration")

class ScheduledTaskCreate(ScheduledTaskBase):
    pass

class ScheduledTaskUpdate(BaseModel):
    scheduled_at: Optional[datetime] = Field(None, description="When the task should execute")
    description: Optional[str] = Field(None, min_length=1, max_length=500, description="Task description")
    recurrence: Optional[Dict[str, Any]] = Field(None, description="Recurrence configuration")

class ScheduledTaskResponse(ScheduledTaskBase):
    id: UUID
    thread_id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# Thread Schemas
class ThreadBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="Thread name")
    description: Optional[str] = Field(None, max_length=500, description="Thread description")
    instructions: Optional[str] = Field(None, description="Global instruction or role description")
    position_x: Optional[float] = Field(None, description="X coordinate on canvas")
    position_y: Optional[float] = Field(None, description="Y coordinate on canvas")

class ThreadCreate(ThreadBase):
    network_id: UUID

class ThreadUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255, description="Thread name")
    description: Optional[str] = Field(None, max_length=500, description="Thread description")
    instructions: Optional[str] = Field(None, description="Global instruction or role description")
    position_x: Optional[float] = Field(None, description="X coordinate on canvas")
    position_y: Optional[float] = Field(None, description="Y coordinate on canvas")

class ThreadResponse(ThreadBase):
    id: UUID
    network_id: UUID
    created_at: datetime
    updated_at: datetime
    scheduled_tasks: List[ScheduledTaskResponse] = []

    class Config:
        from_attributes = True

class ThreadListResponse(BaseModel):
    items: List[ThreadResponse]
    total: int
    page: int
    page_size: int
