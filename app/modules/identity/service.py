import hashlib
import hmac
import secrets
from datetime import UTC, datetime, timedelta

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import access_token_lifetime, refresh_token_lifetime
from app.core.errors import APIError
from app.core.ids import new_id
from app.core.security import create_token, hash_password, verify_password
from app.core.tenant import (
    set_admin_context,
    set_local_context,
    set_login_email,
    set_registration_context,
    set_tenant_context,
    set_user_context,
)
from app.integrations.email import OutboundEmail, email_sender
from app.modules.identity.models import Coach, Entitlement, User
from app.modules.identity.repository import (
    get_coach_for_user,
    get_user,
    get_user_by_email,
)


def _digest(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def _new_random_token() -> str:
    return secrets.token_urlsafe(32)


async def register(
    session: AsyncSession,
    *,
    email: str,
    password: str,
    name: str,
    coach_slug: str,
) -> tuple[User, str]:
    verification_token = _new_random_token()
    user = User(
        id=new_id("usr"),
        email=email.lower(),
        password_hash=hash_password(password),
        role="coach",
        email_verification_hash=_digest(verification_token),
        email_verification_expires_at=datetime.now(UTC) + timedelta(hours=24),
    )
    coach = Coach(id=new_id("co"), user_id=user.id, slug=coach_slug, name=name)
    entitlement = Entitlement(
        id=new_id("ent"),
        coach_id=coach.id,
        product="consultations",
    )

    try:
        async with session.begin():
            await set_registration_context(session)
            await set_login_email(session, email)
            if await get_user_by_email(session, email) is not None:
                raise APIError(
                    422,
                    "validation_failed",
                    "The request is invalid.",
                    {"email": "An account with this email already exists."},
                )
            session.add(user)
            await session.flush()
            await set_user_context(session, user.id)
            await set_tenant_context(session, coach.id)
            session.add_all([coach, entitlement])
    except IntegrityError as exc:
        raise APIError(
            422,
            "validation_failed",
            "The request is invalid.",
            {"coach_slug": "This coach URL is already in use."},
        ) from exc

    await email_sender.send(
        OutboundEmail(
            to=user.email,
            subject="Verify your Falcoon account",
            body=f"Use this verification token to confirm your email: {verification_token}",
        )
    )
    return user, verification_token


async def login(session: AsyncSession, email: str, password: str) -> tuple[User, str, str]:
    async with session.begin():
        await set_login_email(session, email)
        user = await get_user_by_email(session, email)
        if (
            user is None
            or not verify_password(password, user.password_hash)
            or user.email_verified_at is None
        ):
            raise APIError(401, "not_logged_in", "Email or password is incorrect.")
        await set_user_context(session, user.id)
        coach = await get_coach_for_user(session, user.id) if user.role == "coach" else None
        if user.role == "coach" and (coach is None or coach.status != "active"):
            raise APIError(401, "not_logged_in", "Email or password is incorrect.")
        if user.role == "admin":
            await set_admin_context(session)
        if coach is not None:
            await set_tenant_context(session, coach.id)

        access_token = create_token(
            user.id,
            "access",
            access_token_lifetime(),
            role=user.role,
            coach_id=coach.id if coach else None,
            version=user.auth_version,
        )
        refresh_token = create_token(
            user.id,
            "refresh",
            refresh_token_lifetime(),
            version=user.auth_version,
        )
        user.refresh_token_hash = _digest(refresh_token)
        user.refresh_token_expires_at = datetime.now(UTC) + refresh_token_lifetime()
    return user, access_token, refresh_token


async def refresh(session: AsyncSession, raw_refresh_token: str | None) -> tuple[User, str, str]:
    if raw_refresh_token is None:
        raise APIError(401, "not_logged_in", "Authentication is required.")
    from app.core.security import decode_token

    claims = decode_token(raw_refresh_token, "refresh")
    user_id = str(claims["sub"])
    async with session.begin():
        await set_user_context(session, user_id)
        user = await get_user(session, user_id)
        if (
            user is None
            or claims.get("ver", 0) != user.auth_version
            or user.refresh_token_hash is None
            or not hmac.compare_digest(user.refresh_token_hash, _digest(raw_refresh_token))
            or user.refresh_token_expires_at is None
            or user.refresh_token_expires_at <= datetime.now(UTC)
        ):
            raise APIError(401, "not_logged_in", "Authentication is required.")
        coach = await get_coach_for_user(session, user.id) if user.role == "coach" else None
        if user.role == "coach" and (coach is None or coach.status != "active"):
            raise APIError(401, "not_logged_in", "Authentication is required.")
        if user.role == "admin":
            await set_admin_context(session)
        if coach is not None:
            await set_tenant_context(session, coach.id)
        access_token = create_token(
            user.id,
            "access",
            access_token_lifetime(),
            role=user.role,
            coach_id=coach.id if coach else None,
            version=user.auth_version,
        )
        new_refresh_token = create_token(
            user.id,
            "refresh",
            refresh_token_lifetime(),
            version=user.auth_version,
        )
        user.refresh_token_hash = _digest(new_refresh_token)
        user.refresh_token_expires_at = datetime.now(UTC) + refresh_token_lifetime()
    return user, access_token, new_refresh_token


async def logout(session: AsyncSession, user_id: str) -> None:
    user = await get_user(session, user_id)
    if user is None:
        raise APIError(401, "not_logged_in", "Authentication is required.")
    user.refresh_token_hash = None
    user.refresh_token_expires_at = None
    user.auth_version += 1
    await session.commit()


async def verify_email(session: AsyncSession, token: str) -> None:
    token_digest = _digest(token)
    async with session.begin():
        await set_local_context(session, "app.email_verification_hash", token_digest)
        from sqlalchemy import select

        result = await session.execute(
            select(User).where(User.email_verification_hash == token_digest)
        )
        user = result.scalar_one_or_none()
        if (
            user is None
            or user.email_verification_expires_at is None
            or user.email_verification_expires_at <= datetime.now(UTC)
        ):
            raise APIError(
                422,
                "validation_failed",
                "The verification token is invalid or expired.",
                {"token": "invalid_or_expired"},
            )
        await set_user_context(session, user.id)
        user.email_verified_at = datetime.now(UTC)
        user.email_verification_hash = None
        user.email_verification_expires_at = None


async def request_password_reset(session: AsyncSession, email: str) -> None:
    reset_token = _new_random_token()
    recipient: str | None = None
    async with session.begin():
        await set_login_email(session, email)
        user = await get_user_by_email(session, email)
        if user is not None:
            await set_user_context(session, user.id)
            user.password_reset_hash = _digest(reset_token)
            user.password_reset_expires_at = datetime.now(UTC) + timedelta(hours=1)
            recipient = user.email
    if recipient is not None:
        await email_sender.send(
            OutboundEmail(
                to=recipient,
                subject="Reset your Falcoon password",
                body=f"Use this password reset token within one hour: {reset_token}",
            )
        )


async def confirm_password_reset(session: AsyncSession, token: str, password: str) -> None:
    token_digest = _digest(token)
    async with session.begin():
        await set_local_context(session, "app.password_reset_hash", token_digest)
        from sqlalchemy import select

        result = await session.execute(select(User).where(User.password_reset_hash == token_digest))
        user = result.scalar_one_or_none()
        if (
            user is None
            or user.password_reset_expires_at is None
            or user.password_reset_expires_at <= datetime.now(UTC)
        ):
            raise APIError(
                422,
                "validation_failed",
                "The password reset token is invalid, expired or already used.",
                {"token": "invalid_or_expired_or_used"},
            )
        await set_user_context(session, user.id)
        user.password_hash = hash_password(password)
        user.password_reset_hash = None
        user.password_reset_expires_at = None
        user.refresh_token_hash = None
        user.refresh_token_expires_at = None
        user.auth_version += 1


async def create_website_key(
    session: AsyncSession,
    coach_id: str,
    allowed_domains: list[str],
):
    from app.modules.identity.models import WebsiteKey

    raw_key = f"fk_live_{_new_random_token()}"
    website_key = WebsiteKey(
        id=new_id("wkey"),
        coach_id=coach_id,
        key_hash=_digest(raw_key),
        allowed_domains=allowed_domains,
    )
    session.add(website_key)
    await session.commit()
    return website_key, raw_key


async def get_website_key(
    session: AsyncSession,
    key_id: str,
    coach_id: str,
):
    from sqlalchemy import select

    from app.modules.identity.models import WebsiteKey

    result = await session.execute(
        select(WebsiteKey).where(
            WebsiteKey.id == key_id,
            WebsiteKey.coach_id == coach_id,
        )
    )
    website_key = result.scalar_one_or_none()
    if website_key is None:
        raise APIError(404, "not_found", "The requested resource was not found.")
    return website_key


async def list_website_keys(session: AsyncSession, coach_id: str):
    from sqlalchemy import select

    from app.modules.identity.models import WebsiteKey

    result = await session.execute(
        select(WebsiteKey)
        .where(WebsiteKey.coach_id == coach_id)
        .order_by(WebsiteKey.created_at.desc(), WebsiteKey.id.desc())
    )
    return list(result.scalars())


async def revoke_website_key(session: AsyncSession, key_id: str, coach_id: str):
    website_key = await get_website_key(session, key_id, coach_id)
    if website_key.revoked_at is None:
        website_key.revoked_at = datetime.now(UTC)
        await session.commit()
    return website_key
