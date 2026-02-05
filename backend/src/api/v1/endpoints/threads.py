from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from uuid import UUID

from src.database import get_db
from src.schemas.thread import (
    ThreadCreate,
    ThreadUpdate,
    ThreadResponse,
    ThreadListResponse,
    ScheduledTaskCreate,
    ScheduledTaskUpdate,
    ScheduledTaskResponse
)
from src.crud import thread as thread_crud
from src.crud import network as network_crud
from src.crud import session as session_crud
from src.api.dependencies.auth import get_current_user
from src.models.user import User

router = APIRouter(prefix="/threads", tags=["threads"])

@router.get("/", response_model=ThreadListResponse)
async def list_threads(
    network_id: UUID,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List all threads for a specific network."""
    # Verify network access
    network = await network_crud.get_network(db, network_id)
    if not network:
        raise HTTPException(status_code=404, detail="Network not found")
    
    session = await session_crud.get_session(db, network.session_id)
    if session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to access this network")

    skip = (page - 1) * page_size
    threads = await thread_crud.get_network_threads(db, network_id, skip=skip, limit=page_size)
    total = await thread_crud.count_network_threads(db, network_id)
    
    return ThreadListResponse(
        items=[ThreadResponse.model_validate(t) for t in threads],
        total=total,
        page=page,
        page_size=page_size
    )

@router.post("/", response_model=ThreadResponse, status_code=status.HTTP_201_CREATED)
async def create_thread(
    thread_in: ThreadCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new thread."""
    # Verify network access
    network = await network_crud.get_network(db, thread_in.network_id)
    if not network:
        raise HTTPException(status_code=404, detail="Network not found")
    
    session = await session_crud.get_session(db, network.session_id)
    if session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to create threads in this network")

    thread = await thread_crud.create_thread(db, thread_in)
    return ThreadResponse.model_validate(thread)

@router.get("/{thread_id}", response_model=ThreadResponse)
async def get_thread(
    thread_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific thread."""
    thread = await thread_crud.get_thread(db, thread_id)
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
    
    # Verify network access
    network = await network_crud.get_network(db, thread.network_id)
    session = await session_crud.get_session(db, network.session_id)
    if session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to access this thread")
        
    return ThreadResponse.model_validate(thread)

@router.patch("/{thread_id}", response_model=ThreadResponse)
async def update_thread(
    thread_id: UUID,
    thread_in: ThreadUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a thread."""
    thread = await thread_crud.get_thread(db, thread_id)
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
        
    network = await network_crud.get_network(db, thread.network_id)
    session = await session_crud.get_session(db, network.session_id)
    if session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this thread")
    
    updated_thread = await thread_crud.update_thread(db, thread_id, thread_in)
    return ThreadResponse.model_validate(updated_thread)

@router.delete("/{thread_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_thread(
    thread_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a thread."""
    thread = await thread_crud.get_thread(db, thread_id)
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
        
    network = await network_crud.get_network(db, thread.network_id)
    session = await session_crud.get_session(db, network.session_id)
    if session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this thread")
    
    await thread_crud.delete_thread(db, thread_id)

# Scheduled Tasks endpoints
@router.post("/{thread_id}/tasks", response_model=ScheduledTaskResponse, status_code=status.HTTP_201_CREATED)
async def create_scheduled_task(
    thread_id: UUID,
    task_in: ScheduledTaskCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a scheduled task for a thread."""
    thread = await thread_crud.get_thread(db, thread_id)
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
    
    network = await network_crud.get_network(db, thread.network_id)
    session = await session_crud.get_session(db, network.session_id)
    if session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to create tasks for this thread")
    
    task = await thread_crud.create_scheduled_task(db, thread_id, task_in)
    return ScheduledTaskResponse.model_validate(task)

@router.get("/{thread_id}/tasks", response_model=List[ScheduledTaskResponse])
async def list_scheduled_tasks(
    thread_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List all scheduled tasks for a thread."""
    thread = await thread_crud.get_thread(db, thread_id)
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
    
    network = await network_crud.get_network(db, thread.network_id)
    session = await session_crud.get_session(db, network.session_id)
    if session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to access this thread")
    
    tasks = await thread_crud.get_thread_tasks(db, thread_id)
    return [ScheduledTaskResponse.model_validate(t) for t in tasks]

@router.patch("/tasks/{task_id}", response_model=ScheduledTaskResponse)
async def update_scheduled_task(
    task_id: UUID,
    task_in: ScheduledTaskUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a scheduled task."""
    task = await thread_crud.get_scheduled_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    thread = await thread_crud.get_thread(db, task.thread_id)
    network = await network_crud.get_network(db, thread.network_id)
    session = await session_crud.get_session(db, network.session_id)
    if session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this task")
    
    updated_task = await thread_crud.update_scheduled_task(db, task_id, task_in)
    return ScheduledTaskResponse.model_validate(updated_task)

@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_scheduled_task(
    task_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a scheduled task."""
    task = await thread_crud.get_scheduled_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    thread = await thread_crud.get_thread(db, task.thread_id)
    network = await network_crud.get_network(db, thread.network_id)
    session = await session_crud.get_session(db, network.session_id)
    if session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this task")
    
    await thread_crud.delete_scheduled_task(db, task_id)
