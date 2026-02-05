from typing import List, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from src.models.network import Network
from src.schemas.network import NetworkCreate, NetworkUpdate

async def get_network(db: AsyncSession, network_id: UUID) -> Optional[Network]:
    result = await db.execute(select(Network).where(Network.id == network_id))
    return result.scalar_one_or_none()

async def get_session_networks(
    db: AsyncSession, 
    session_id: UUID, 
    skip: int = 0, 
    limit: int = 100
) -> List[Network]:
    result = await db.execute(
        select(Network)
        .where(Network.session_id == session_id)
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())

async def count_session_networks(db: AsyncSession, session_id: UUID) -> int:
    result = await db.execute(
        select(func.count())
        .select_from(Network)
        .where(Network.session_id == session_id)
    )
    return result.scalar_one()

async def create_network(db: AsyncSession, network_in: NetworkCreate) -> Network:
    db_network = Network(**network_in.model_dump())
    db.add(db_network)
    await db.commit()
    await db.refresh(db_network)
    return db_network

async def update_network(
    db: AsyncSession, 
    network_id: UUID, 
    network_in: NetworkUpdate
) -> Network:
    db_network = await get_network(db, network_id)
    if not db_network:
        return None
    
    update_data = network_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_network, field, value)
    
    await db.commit()
    await db.refresh(db_network)
    return db_network

async def delete_network(db: AsyncSession, network_id: UUID) -> bool:
    db_network = await get_network(db, network_id)
    if not db_network:
        return False
    
    await db.delete(db_network)
    await db.commit()
    return True
