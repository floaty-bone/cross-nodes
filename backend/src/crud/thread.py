from typing import List, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from src.models.thread import Thread, ScheduledTask
from src.schemas.thread import ThreadCreate, ThreadUpdate, ScheduledTaskCreate, ScheduledTaskUpdate

# Thread CRUD operations
async def get_thread(db: AsyncSession, thread_id: UUID) -> Optional[Thread]:
    result = await db.execute(
        select(Thread)
        .options(selectinload(Thread.scheduled_tasks))
        .where(Thread.id == thread_id)
    )
    return result.scalar_one_or_none()

async def get_network_threads(
    db: AsyncSession, 
    network_id: UUID, 
    skip: int = 0, 
    limit: int = 100
) -> List[Thread]:
    result = await db.execute(
        select(Thread)
        .options(selectinload(Thread.scheduled_tasks))
        .where(Thread.network_id == network_id)
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())

async def count_network_threads(db: AsyncSession, network_id: UUID) -> int:
    result = await db.execute(
        select(func.count())
        .select_from(Thread)
        .where(Thread.network_id == network_id)
    )
    return result.scalar_one()

async def create_thread(db: AsyncSession, thread_in: ThreadCreate) -> Thread:
    db_thread = Thread(**thread_in.model_dump())
    db.add(db_thread)
    await db.commit()
    await db.refresh(db_thread)
    
    # Eagerly load the scheduled_tasks relationship to avoid lazy-loading issues
    result = await db.execute(
        select(Thread)
        .options(selectinload(Thread.scheduled_tasks))
        .where(Thread.id == db_thread.id)
    )
    return result.scalar_one()

async def update_thread(
    db: AsyncSession, 
    thread_id: UUID, 
    thread_in: ThreadUpdate
) -> Thread:
    db_thread = await get_thread(db, thread_id)
    if not db_thread:
        return None
    
    update_data = thread_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_thread, field, value)
    
    await db.commit()
    await db.refresh(db_thread)
    
    # Eagerly load the scheduled_tasks relationship
    result = await db.execute(
        select(Thread)
        .options(selectinload(Thread.scheduled_tasks))
        .where(Thread.id == db_thread.id)
    )
    return result.scalar_one()

async def delete_thread(db: AsyncSession, thread_id: UUID) -> bool:
    db_thread = await get_thread(db, thread_id)
    if not db_thread:
        return False
    
    await db.delete(db_thread)
    await db.commit()
    return True

# ScheduledTask CRUD operations
async def get_scheduled_task(db: AsyncSession, task_id: UUID) -> Optional[ScheduledTask]:
    result = await db.execute(select(ScheduledTask).where(ScheduledTask.id == task_id))
    return result.scalar_one_or_none()

async def get_thread_tasks(
    db: AsyncSession, 
    thread_id: UUID
) -> List[ScheduledTask]:
    result = await db.execute(
        select(ScheduledTask)
        .where(ScheduledTask.thread_id == thread_id)
    )
    return list(result.scalars().all())

async def create_scheduled_task(
    db: AsyncSession, 
    thread_id: UUID,
    task_in: ScheduledTaskCreate
) -> ScheduledTask:
    db_task = ScheduledTask(thread_id=thread_id, **task_in.model_dump())
    db.add(db_task)
    await db.commit()
    await db.refresh(db_task)
    return db_task

async def update_scheduled_task(
    db: AsyncSession, 
    task_id: UUID, 
    task_in: ScheduledTaskUpdate
) -> ScheduledTask:
    db_task = await get_scheduled_task(db, task_id)
    if not db_task:
        return None
    
    update_data = task_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_task, field, value)
    
    await db.commit()
    await db.refresh(db_task)
    return db_task

async def delete_scheduled_task(db: AsyncSession, task_id: UUID) -> bool:
    db_task = await get_scheduled_task(db, task_id)
    if not db_task:
        return False
    
    await db.delete(db_task)
    await db.commit()
    return True
