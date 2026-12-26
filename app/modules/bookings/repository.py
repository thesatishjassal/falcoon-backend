from sqlalchemy.ext.asyncio import AsyncSession

from app.core.repository import get_owned_record
from app.modules.bookings.models import Booking


async def get_booking(db: AsyncSession, booking_id: str, coach_id: str) -> Booking:
    return await get_owned_record(db, Booking, booking_id, coach_id)
