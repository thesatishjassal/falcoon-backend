from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.identity.models import Coach, User, WebsiteKey


async def get_user_by_email(session: AsyncSession, email: str) -> User | None:
    result = await session.execute(select(User).where(func.lower(User.email) == email.lower()))
    return result.scalar_one_or_none()


async def get_user(session: AsyncSession, user_id: str) -> User | None:
    return await session.get(User, user_id)


async def get_coach_for_user(session: AsyncSession, user_id: str) -> Coach | None:
    result = await session.execute(select(Coach).where(Coach.user_id == user_id))
    return result.scalar_one_or_none()


async def get_coach_by_slug(session: AsyncSession, slug: str) -> Coach | None:
    result = await session.execute(select(Coach).where(Coach.slug == slug))
    return result.scalar_one_or_none()


async def get_website_key_by_hash(session: AsyncSession, key_hash: str) -> WebsiteKey | None:
    result = await session.execute(select(WebsiteKey).where(WebsiteKey.key_hash == key_hash))
    return result.scalar_one_or_none()
