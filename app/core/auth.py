from dataclasses import dataclass
from datetime import timedelta
from typing import Annotated

from fastapi import Cookie, Depends

from app.core.config import get_settings
from app.core.errors import APIError
from app.core.security import decode_token


@dataclass(frozen=True)
class AuthenticatedUser:
    user_id: str
    role: str
    coach_id: str | None


async def get_current_user(
    access_token: Annotated[str | None, Cookie(alias="access_token")] = None,
) -> AuthenticatedUser:
    if access_token is None:
        raise APIError(401, "not_logged_in", "Authentication is required.")
    claims = decode_token(access_token, "access")
    role = claims.get("role")
    coach_id = claims.get("coach_id")
    if not isinstance(role, str):
        raise APIError(401, "not_logged_in", "Authentication is required.")
    if coach_id is not None and not isinstance(coach_id, str):
        raise APIError(401, "not_logged_in", "Authentication is required.")
    return AuthenticatedUser(user_id=str(claims["sub"]), role=role, coach_id=coach_id)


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


def access_token_lifetime() -> timedelta:
    return timedelta(minutes=get_settings().access_token_minutes)


def refresh_token_lifetime() -> timedelta:
    return timedelta(days=get_settings().refresh_token_days)
