from sqlalchemy.ext.asyncio import AsyncSession

from app.core.repository import get_owned_record
from app.modules.catalogue.models import Page, Session


async def get_session(
    db: AsyncSession,
    session_id: str,
    coach_id: str,
) -> Session:
    return await get_owned_record(db, Session, session_id, coach_id)


async def get_page(db: AsyncSession, page_id: str, coach_id: str) -> Page:
    return await get_owned_record(db, Page, page_id, coach_id)
