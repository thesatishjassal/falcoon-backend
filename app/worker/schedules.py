from datetime import UTC, datetime

from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.modules.bookings.models import Booking


async def expire_unpaid_holds(sessions: async_sessionmaker[AsyncSession]) -> int:
    async with sessions() as session:
        async with session.begin():
            result = await session.execute(
                update(Booking)
                .where(
                    Booking.status == "held",
                    Booking.hold_expires_at <= datetime.now(UTC),
                )
                .values(status="expired")
            )
            return result.rowcount or 0
