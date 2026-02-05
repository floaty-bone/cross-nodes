from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from uuid import UUID

from src.database import get_db
from src.schemas.network import (
    NetworkCreate,
    NetworkUpdate,
    NetworkResponse,
    NetworkListResponse
)
from src.crud import network as network_crud
from src.crud import session as session_crud
from src.api.dependencies.auth import get_current_user
from src.models.user import User

router = APIRouter(prefix="/networks", tags=["networks"])

@router.get("/", response_model=NetworkListResponse)
async def list_networks(
    session_id: UUID,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List all networks for a specific session."""
    # Verify session access
    session = await session_crud.get_session(db, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to access this session")

    skip = (page - 1) * page_size
    networks = await network_crud.get_session_networks(db, session_id, skip=skip, limit=page_size)
    total = await network_crud.count_session_networks(db, session_id)
    
    return NetworkListResponse(
        items=[NetworkResponse.model_validate(n) for n in networks],
        total=total,
        page=page,
        page_size=page_size
    )

@router.post("/", response_model=NetworkResponse, status_code=status.HTTP_201_CREATED)
async def create_network(
    network_in: NetworkCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new network."""
    # Verify session access
    session = await session_crud.get_session(db, network_in.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to create networks in this session")

    network = await network_crud.create_network(db, network_in)
    return NetworkResponse.model_validate(network)

@router.get("/{network_id}", response_model=NetworkResponse)
async def get_network(
    network_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific network."""
    network = await network_crud.get_network(db, network_id)
    if not network:
        raise HTTPException(status_code=404, detail="Network not found")
    
    # Verify session access (indirectly verifies ownership via session)
    session = await session_crud.get_session(db, network.session_id)
    if session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to access this network")
        
    return NetworkResponse.model_validate(network)

@router.patch("/{network_id}", response_model=NetworkResponse)
async def update_network(
    network_id: UUID,
    network_in: NetworkUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a network."""
    network = await network_crud.get_network(db, network_id)
    if not network:
        raise HTTPException(status_code=404, detail="Network not found")
        
    session = await session_crud.get_session(db, network.session_id)
    if session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this network")
    
    updated_network = await network_crud.update_network(db, network_id, network_in)
    return NetworkResponse.model_validate(updated_network)

@router.delete("/{network_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_network(
    network_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a network."""
    network = await network_crud.get_network(db, network_id)
    if not network:
        raise HTTPException(status_code=404, detail="Network not found")
        
    session = await session_crud.get_session(db, network.session_id)
    if session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this network")
    
    await network_crud.delete_network(db, network_id)
