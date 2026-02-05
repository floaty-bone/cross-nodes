from pydantic import BaseModel, Field
from typing import Optional, List
from uuid import UUID
from datetime import datetime

class ToolBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="Tool name")
    description: Optional[str] = Field(None, max_length=500, description="Tool description")
    tool_type: str = Field(..., min_length=1, max_length=100, description="Type of tool")
    configuration: Optional[str] = Field(None, description="Tool configuration as JSON string")
    is_active: bool = Field(True, description="Whether the tool is active")
    position_x: Optional[float] = Field(None, description="X coordinate on canvas")
    position_y: Optional[float] = Field(None, description="Y coordinate on canvas")

class ToolCreate(ToolBase):
    network_id: UUID
    thread_id: Optional[UUID] = None

class ToolUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255, description="Tool name")
    description: Optional[str] = Field(None, max_length=500, description="Tool description")
    tool_type: Optional[str] = Field(None, min_length=1, max_length=100, description="Type of tool")
    configuration: Optional[str] = Field(None, description="Tool configuration as JSON string")
    is_active: Optional[bool] = Field(None, description="Whether the tool is active")
    position_x: Optional[float] = Field(None, description="X coordinate on canvas")
    position_y: Optional[float] = Field(None, description="Y coordinate on canvas")
    thread_id: Optional[UUID] = Field(None, description="Parent thread ID (for connections)")

class ToolResponse(ToolBase):
    id: UUID
    network_id: UUID
    thread_id: Optional[UUID]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class ToolListResponse(BaseModel):
    items: List[ToolResponse]
    total: int
    page: int
    page_size: int
