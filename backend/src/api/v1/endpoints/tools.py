from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from uuid import UUID

from src.database import get_db
from src.schemas.tool import (
    ToolCreate,
    ToolUpdate,
    ToolResponse,
    ToolListResponse
)
from src.crud import tool as tool_crud
from src.crud import thread as thread_crud
from src.crud import network as network_crud
from src.crud import session as session_crud
from src.api.dependencies.auth import get_current_user
from src.models.user import User

router = APIRouter(prefix="/tools", tags=["tools"])

@router.get("/", response_model=ToolListResponse)
async def list_tools(
    network_id: UUID,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List all tools for a specific network."""
    # Verify network access
    network = await network_crud.get_network(db, network_id)
    if not network:
        raise HTTPException(status_code=404, detail="Network not found")
    
    session = await session_crud.get_session(db, network.session_id)
    if session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to access this network")

    skip = (page - 1) * page_size
    tools = await tool_crud.get_network_tools(db, network_id, skip=skip, limit=page_size)
    total = await tool_crud.count_network_tools(db, network_id)
    
    return ToolListResponse(
        items=[ToolResponse.model_validate(t) for t in tools],
        total=total,
        page=page,
        page_size=page_size
    )

@router.post("/", response_model=ToolResponse, status_code=status.HTTP_201_CREATED)
async def create_tool(
    tool_in: ToolCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new tool."""
    # Verify network access
    network = await network_crud.get_network(db, tool_in.network_id)
    if not network:
        raise HTTPException(status_code=404, detail="Network not found")
    
    session = await session_crud.get_session(db, network.session_id)
    if session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to create tools in this network")

    # If thread_id is provided, verify it exists and belongs to the network
    if tool_in.thread_id:
        thread = await thread_crud.get_thread(db, tool_in.thread_id)
        if not thread:
            raise HTTPException(status_code=404, detail="Thread not found")
        if thread.network_id != tool_in.network_id:
            raise HTTPException(status_code=400, detail="Thread does not belong to this network")

    tool = await tool_crud.create_tool(db, tool_in)
    return ToolResponse.model_validate(tool)

@router.get("/{tool_id}", response_model=ToolResponse)
async def get_tool(
    tool_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific tool."""
    tool = await tool_crud.get_tool(db, tool_id)
    if not tool:
        raise HTTPException(status_code=404, detail="Tool not found")
    
    # Verify network access
    network = await network_crud.get_network(db, tool.network_id)
    session = await session_crud.get_session(db, network.session_id)
    if session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to access this tool")
        
    return ToolResponse.model_validate(tool)

@router.patch("/{tool_id}", response_model=ToolResponse)
async def update_tool(
    tool_id: UUID,
    tool_in: ToolUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a tool."""
    tool = await tool_crud.get_tool(db, tool_id)
    if not tool:
        raise HTTPException(status_code=404, detail="Tool not found")
        
    network = await network_crud.get_network(db, tool.network_id)
    session = await session_crud.get_session(db, network.session_id)
    if session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this tool")
    
    # If updating thread_id, verify the thread exists and belongs to the network
    if tool_in.thread_id is not None:
        if tool_in.thread_id:  # Not None and not empty
            thread = await thread_crud.get_thread(db, tool_in.thread_id)
            if not thread:
                raise HTTPException(status_code=404, detail="Thread not found")
            if thread.network_id != tool.network_id:
                raise HTTPException(status_code=400, detail="Thread does not belong to this network")
    
    updated_tool = await tool_crud.update_tool(db, tool_id, tool_in)
    return ToolResponse.model_validate(updated_tool)

@router.delete("/{tool_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tool(
    tool_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a tool."""
    tool = await tool_crud.get_tool(db, tool_id)
    if not tool:
        raise HTTPException(status_code=404, detail="Tool not found")
        
    network = await network_crud.get_network(db, tool.network_id)
    session = await session_crud.get_session(db, network.session_id)
    if session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this tool")
    
    await tool_crud.delete_tool(db, tool_id)
