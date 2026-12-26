from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.ai.models import AIRun


async def list_runs(db: AsyncSession, coach_id: str, limit: int) -> list[AIRun]:
    result = await db.execute(
        select(AIRun)
        .where(AIRun.coach_id == coach_id)
        .order_by(AIRun.created_at.desc(), AIRun.id.desc())
        .limit(limit)
    )
    return list(result.scalars())
