from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.payments.models import Payment


async def get_payment_for_booking(
    db: AsyncSession,
    booking_id: str,
    coach_id: str,
) -> Payment | None:
    result = await db.execute(
        select(Payment).where(Payment.booking_id == booking_id, Payment.coach_id == coach_id)
    )
    return result.scalar_one_or_none()
