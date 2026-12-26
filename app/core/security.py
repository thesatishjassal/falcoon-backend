from datetime import UTC, datetime, timedelta
from typing import Literal
from uuid import uuid4

import jwt
from fastapi import Request
from pwdlib import PasswordHash

from app.core.config import get_settings
from app.core.errors import APIError

password_hash = PasswordHash.recommended()
TokenType = Literal["access", "refresh", "verify_email", "reset_password"]


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, encoded_hash: str) -> bool:
    return password_hash.verify(password, encoded_hash)


def create_token(
    subject: str,
    token_type: TokenType,
    expires_delta: timedelta,
    *,
    role: str | None = None,
    coach_id: str | None = None,
    version: int | None = None,
) -> str:
    now = datetime.now(UTC)
    claims: dict[str, str | int] = {
        "sub": subject,
        "type": token_type,
        "jti": uuid4().hex,
        "iat": int(now.timestamp()),
        "exp": int((now + expires_delta).timestamp()),
    }
    if role is not None:
        claims["role"] = role
    if coach_id is not None:
        claims["coach_id"] = coach_id
    if version is not None:
        claims["ver"] = version
    return jwt.encode(claims, get_settings().jwt_secret, algorithm="HS256")


def decode_token(token: str, expected_type: TokenType) -> dict[str, object]:
    try:
        claims = jwt.decode(token, get_settings().jwt_secret, algorithms=["HS256"])
    except jwt.InvalidTokenError as exc:
        raise APIError(401, "not_logged_in", "Authentication is required.") from exc
    if claims.get("type") != expected_type or not isinstance(claims.get("sub"), str):
        raise APIError(401, "not_logged_in", "Authentication is required.")
    return claims


def require_same_origin(request: Request) -> None:
    origin = request.headers.get("origin")
    if origin not in get_settings().allowed_origins:
        raise APIError(403, "invalid_origin", "The request origin is not allowed.")
