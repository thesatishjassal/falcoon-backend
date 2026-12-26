from dataclasses import dataclass
from datetime import timedelta
from typing import Annotated

from fastapi import Cookie, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import get_session
from app.core.errors import APIError
from app.core.security import decode_token
from app.core.tenant import set_admin_context, set_tenant_context, set_user_context
from app.modules.identity.repository import get_coach_for_user, get_user


@dataclass(frozen=True)
class AuthenticatedUser:
    user_id: str
    role: str
    coach_id: str | None


async def get_current_user(
    session: Annotated[AsyncSession, Depends(get_session)],
    access_token: Annotated[str | None, Cookie(alias="access_token")] = None,
) -> AuthenticatedUser:
    if access_token is None:
        raise APIError(401, "not_logged_in", "Authentication is required.")
    claims = decode_token(access_token, "access")
    user_id = str(claims["sub"])
    await set_user_context(session, user_id)
    user = await get_user(session, user_id)
    if user is None:
        raise APIError(401, "not_logged_in", "Authentication is required.")
    if claims.get("ver", 0) != user.auth_version:
        raise APIError(401, "not_logged_in", "Authentication is required.")
    coach_id = None
    if user.role == "coach":
        coach = await get_coach_for_user(session, user.id)
        if coach is None or coach.status != "active":
            raise APIError(401, "not_logged_in", "Authentication is required.")
        coach_id = coach.id
        await set_tenant_context(session, coach_id)
    elif user.role == "admin":
        await set_admin_context(session)
    return AuthenticatedUser(user_id=user.id, role=user.role, coach_id=coach_id)


async def get_current_coach(
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
) -> AuthenticatedUser:
    if user.role != "coach" or user.coach_id is None:
        raise APIError(403, "forbidden", "Coach access is required.")
    return user


async def get_current_client(
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
) -> AuthenticatedUser:
    if user.role != "client":
        raise APIError(403, "forbidden", "Client access is required.")
    return user


async def get_current_admin(
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
) -> AuthenticatedUser:
    if user.role != "admin":
        raise APIError(403, "forbidden", "Admin access is required.")
    return user


def coach_id_from_user(user: AuthenticatedUser) -> str:
    if user.coach_id is None:
        raise APIError(403, "forbidden", "Coach access is required.")
    return user.coach_id


def access_token_lifetime() -> timedelta:
    return timedelta(minutes=get_settings().access_token_minutes)


def refresh_token_lifetime() -> timedelta:
    return timedelta(days=get_settings().refresh_token_days)
