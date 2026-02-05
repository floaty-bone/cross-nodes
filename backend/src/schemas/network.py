from pydantic import BaseModel, Field
from typing import Optional, List
from uuid import UUID
from datetime import datetime

class NetworkBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="Network name")
    description: Optional[str] = Field(None, max_length=500, description="Network description")
    viewport_zoom: Optional[float] = Field(None, description="Canvas zoom level")
    viewport_x: Optional[float] = Field(None, description="Canvas pan X position")
    viewport_y: Optional[float] = Field(None, description="Canvas pan Y position")

class NetworkCreate(NetworkBase):
    session_id: UUID

class NetworkUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255, description="Network name")
    description: Optional[str] = Field(None, max_length=500, description="Network description")
    viewport_zoom: Optional[float] = Field(None, description="Canvas zoom level")
    viewport_x: Optional[float] = Field(None, description="Canvas pan X position")
    viewport_y: Optional[float] = Field(None, description="Canvas pan Y position")

class NetworkResponse(NetworkBase):
    id: UUID
    session_id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class NetworkListResponse(BaseModel):
    items: List[NetworkResponse]
    total: int
    page: int
    page_size: int
