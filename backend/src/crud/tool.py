from typing import List, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from src.models.tool import Tool
from src.schemas.tool import ToolCreate, ToolUpdate

async def get_tool(db: AsyncSession, tool_id: UUID) -> Optional[Tool]:
    result = await db.execute(select(Tool).where(Tool.id == tool_id))
    return result.scalar_one_or_none()

async def get_network_tools(
    db: AsyncSession, 
    network_id: UUID, 
    skip: int = 0, 
    limit: int = 100
) -> List[Tool]:
    result = await db.execute(
        select(Tool)
        .where(Tool.network_id == network_id)
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())

async def count_network_tools(db: AsyncSession, network_id: UUID) -> int:
    result = await db.execute(
        select(func.count())
        .select_from(Tool)
        .where(Tool.network_id == network_id)
    )
    return result.scalar_one()

async def get_thread_tools(
    db: AsyncSession, 
    thread_id: UUID, 
    skip: int = 0, 
    limit: int = 100
) -> List[Tool]:
    result = await db.execute(
        select(Tool)
        .where(Tool.thread_id == thread_id)
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())

async def count_thread_tools(db: AsyncSession, thread_id: UUID) -> int:
    result = await db.execute(
        select(func.count())
        .select_from(Tool)
        .where(Tool.thread_id == thread_id)
    )
    return result.scalar_one()

async def create_tool(db: AsyncSession, tool_in: ToolCreate) -> Tool:
    db_tool = Tool(**tool_in.model_dump())
    db.add(db_tool)
    await db.commit()
    await db.refresh(db_tool)
    return db_tool

async def update_tool(
    db: AsyncSession, 
    tool_id: UUID, 
    tool_in: ToolUpdate
) -> Tool:
    db_tool = await get_tool(db, tool_id)
    if not db_tool:
        return None
    
    update_data = tool_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_tool, field, value)
    
    await db.commit()
    await db.refresh(db_tool)
    return db_tool

async def delete_tool(db: AsyncSession, tool_id: UUID) -> bool:
    db_tool = await get_tool(db, tool_id)
    if not db_tool:
        return False
    
    await db.delete(db_tool)
    await db.commit()
    return True
