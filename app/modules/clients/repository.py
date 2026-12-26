from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.clients.models import Client


async def get_client(db: AsyncSession, client_id: str, coach_id: str) -> Client | None:
    result = await db.execute(
        select(Client).where(Client.id == client_id, Client.coach_id == coach_id)
    )
    return result.scalar_one_or_none()
