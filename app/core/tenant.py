from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import AuthenticatedUser
from app.core.errors import APIError


async def set_tenant_context(session: AsyncSession, coach_id: str) -> None:
    await session.execute(
        text("SELECT set_config('app.coach_id', :coach_id, true)"),
        {"coach_id": coach_id},
    )


async def bind_user_tenant(session: AsyncSession, user: AuthenticatedUser) -> str:
    if user.coach_id is None:
        raise APIError(403, "forbidden", "Coach access is required.")
    await set_tenant_context(session, user.coach_id)
    return user.coach_id
