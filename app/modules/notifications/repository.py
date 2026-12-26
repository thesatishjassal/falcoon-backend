from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.notifications.models import Notification


async def list_notifications(
    db: AsyncSession,
    coach_id: str,
    limit: int,
) -> list[Notification]:
    result = await db.execute(
        select(Notification)
        .where(Notification.coach_id == coach_id)
        .order_by(Notification.created_at.desc(), Notification.id.desc())
        .limit(limit)
    )
    return list(result.scalars())
