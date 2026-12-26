import hashlib
from dataclasses import dataclass
from typing import Annotated
from urllib.parse import urlsplit

from fastapi import Depends, Header, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.core.errors import APIError
from app.core.tenant import set_local_context, set_tenant_context
from app.modules.identity.models import WebsiteKey
from app.modules.identity.repository import get_website_key_by_hash


@dataclass(frozen=True)
class WebsiteAccess:
    coach_id: str


async def require_website_key(
    request: Request,
    session: Annotated[AsyncSession, Depends(get_session)],
    website_key: Annotated[str | None, Header(alias="X-Website-Key")] = None,
) -> WebsiteAccess:
    if not website_key:
        raise APIError(401, "invalid_website_key", "A valid website key is required.")

    key_hash = hashlib.sha256(website_key.encode()).hexdigest()
    await set_local_context(session, "app.website_key_hash", key_hash)
    key: WebsiteKey | None = await get_website_key_by_hash(session, key_hash)
    if key is None:
        raise APIError(401, "invalid_website_key", "A valid website key is required.")
    if key.revoked_at is not None:
        raise APIError(403, "key_revoked", "This website key has been revoked.")

    origin = request.headers.get("origin")
    parsed_origin = urlsplit(origin) if origin else None
    hostname = parsed_origin.hostname.lower() if parsed_origin and parsed_origin.hostname else None
    if (
        parsed_origin is None
        or parsed_origin.scheme not in {"http", "https"}
        or hostname is None
        or hostname not in key.allowed_domains
    ):
        raise APIError(403, "domain_not_allowed", "This website domain is not allowed.")

    await set_tenant_context(session, key.coach_id)
    return WebsiteAccess(coach_id=key.coach_id)
