from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import APIError

if TYPE_CHECKING:
    from app.core.auth import AuthenticatedUser


async def set_local_context(session: AsyncSession, key: str, value: str) -> None:
    await session.execute(
        text("SELECT set_config(:setting_name, :setting_value, true)"),
        {"setting_name": key, "setting_value": value},
    )


async def set_tenant_context(session: AsyncSession, coach_id: str) -> None:
    await set_local_context(session, "app.coach_id", coach_id)


async def set_user_context(session: AsyncSession, user_id: str) -> None:
    await set_local_context(session, "app.user_id", user_id)


async def set_login_email(session: AsyncSession, email: str) -> None:
    await set_local_context(session, "app.login_email", email.lower())


async def set_registration_context(session: AsyncSession) -> None:
    await set_local_context(session, "app.registration", "on")


async def set_admin_context(session: AsyncSession) -> None:
    await set_local_context(session, "app.is_admin", "true")


async def bind_user_tenant(session: AsyncSession, user: AuthenticatedUser) -> str:
    if user.coach_id is None:
        raise APIError(403, "forbidden", "Coach access is required.")
    await set_tenant_context(session, user.coach_id)
    return user.coach_id
