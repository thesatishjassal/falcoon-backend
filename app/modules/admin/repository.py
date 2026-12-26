from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.identity.models import Coach


async def get_coach(db: AsyncSession, coach_id: str) -> Coach:
    result = await db.execute(select(Coach).where(Coach.id == coach_id))
    return result.scalar_one()
