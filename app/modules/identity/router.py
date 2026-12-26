from typing import Annotated

from fastapi import APIRouter, Cookie, Depends, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import (
    AuthenticatedUser,
    coach_id_from_user,
    get_current_coach,
    get_current_user,
)
from app.core.config import get_settings
from app.core.database import get_session
from app.core.errors import APIError
from app.core.security import require_same_origin
from app.modules.identity import service
from app.modules.identity.dependencies import WebsiteAccess, require_website_key
from app.modules.identity.schemas import (
    AuthResponse,
    EmailTokenRequest,
    LoginRequest,
    MessageResponse,
    PasswordResetConfirmRequest,
    PasswordResetRequest,
    RegisterRequest,
    UserResponse,
    WebsiteKeyCreate,
    WebsiteKeyCreatedResponse,
    WebsiteKeyResponse,
)

router = APIRouter(
    prefix="/auth",
    tags=["identity"],
    responses={501: {"description": "Endpoint not implemented yet."}},
)
coach_website_keys_router = APIRouter(
    prefix="/coach/website-keys",
    tags=["website keys"],
    responses={501: {"description": "Endpoint not implemented yet."}},
)
public_router = APIRouter(
    prefix="/public",
    tags=["public website"],
    responses={501: {"description": "Endpoint not implemented yet."}},
)


def _set_auth_cookies(response: Response, access_token: str, refresh_token: str) -> None:
    settings = get_settings()
    response.set_cookie(
        "access_token",
        access_token,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
        path="/v1",
        max_age=settings.access_token_minutes * 60,
    )
    response.set_cookie(
        "refresh_token",
        refresh_token,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
        path="/v1/auth",
        max_age=settings.refresh_token_days * 86400,
    )


def _clear_auth_cookies(response: Response) -> None:
    response.delete_cookie("access_token", path="/v1")
    response.delete_cookie("refresh_token", path="/v1/auth")


@router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_same_origin)],
)
async def register(
    request: RegisterRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> AuthResponse:
    user, _verification_token = await service.register(
        session,
        email=str(request.email),
        password=request.password,
        name=request.name,
        coach_slug=request.coach_slug,
    )
    return AuthResponse(user=UserResponse.model_validate(user))


@router.post(
    "/login",
    response_model=AuthResponse,
    dependencies=[Depends(require_same_origin)],
)
async def login(
    request: LoginRequest,
    response: Response,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> AuthResponse:
    user, access_token, refresh_token = await service.login(
        session,
        str(request.email),
        request.password,
    )
    _set_auth_cookies(response, access_token, refresh_token)
    return AuthResponse(user=UserResponse.model_validate(user))


@router.post(
    "/refresh",
    response_model=AuthResponse,
    dependencies=[Depends(require_same_origin)],
)
async def refresh(
    response: Response,
    session: Annotated[AsyncSession, Depends(get_session)],
    refresh_token: Annotated[str | None, Cookie(alias="refresh_token")] = None,
) -> AuthResponse:
    user, access_token, next_refresh_token = await service.refresh(session, refresh_token)
    _set_auth_cookies(response, access_token, next_refresh_token)
    return AuthResponse(user=UserResponse.model_validate(user))


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_same_origin)],
)
async def logout(
    response: Response,
    session: Annotated[AsyncSession, Depends(get_session)],
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
) -> Response:
    await service.logout(session, user.user_id)
    _clear_auth_cookies(response)
    response.status_code = status.HTTP_204_NO_CONTENT
    return response


@router.post(
    "/verify-email",
    response_model=MessageResponse,
    dependencies=[Depends(require_same_origin)],
)
async def verify_email(
    request: EmailTokenRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> MessageResponse:
    await service.verify_email(session, request.token)
    return MessageResponse(message="Email verified.")


@router.post(
    "/password-reset",
    response_model=MessageResponse,
    dependencies=[Depends(require_same_origin)],
)
async def request_password_reset(
    request: PasswordResetRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> MessageResponse:
    await service.request_password_reset(session, str(request.email))
    return MessageResponse(message="If the account exists, a reset email has been sent.")


@router.post(
    "/password-reset/confirm",
    response_model=MessageResponse,
    dependencies=[Depends(require_same_origin)],
)
async def confirm_password_reset(
    request: PasswordResetConfirmRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> MessageResponse:
    await service.confirm_password_reset(session, request.token, request.password)
    return MessageResponse(message="Password reset.")


@router.get("/me", response_model=UserResponse)
async def me(
    session: Annotated[AsyncSession, Depends(get_session)],
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
) -> UserResponse:
    from app.modules.identity.repository import get_user

    account = await get_user(session, user.user_id)
    if account is None:
        raise APIError(401, "not_logged_in", "Authentication is required.")
    return UserResponse.model_validate(account)


@coach_website_keys_router.post(
    "",
    response_model=WebsiteKeyCreatedResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_same_origin)],
)
async def create_website_key(
    request: WebsiteKeyCreate,
    user: Annotated[AuthenticatedUser, Depends(get_current_coach)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> WebsiteKeyCreatedResponse:
    website_key, raw_key = await service.create_website_key(
        session,
        coach_id_from_user(user),
        request.allowed_domains,
    )
    return WebsiteKeyCreatedResponse(
        id=website_key.id,
        allowed_domains=website_key.allowed_domains,
        revoked_at=website_key.revoked_at,
        website_key=raw_key,
    )


@coach_website_keys_router.get("", response_model=list[WebsiteKeyResponse])
async def list_website_keys(
    user: Annotated[AuthenticatedUser, Depends(get_current_coach)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> list[WebsiteKeyResponse]:
    keys = await service.list_website_keys(session, coach_id_from_user(user))
    return [WebsiteKeyResponse.model_validate(key) for key in keys]


@coach_website_keys_router.delete(
    "/{key_id}",
    response_model=WebsiteKeyResponse,
    dependencies=[Depends(require_same_origin)],
)
async def revoke_website_key(
    key_id: str,
    user: Annotated[AuthenticatedUser, Depends(get_current_coach)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> WebsiteKeyResponse:
    key = await service.revoke_website_key(session, key_id, coach_id_from_user(user))
    return WebsiteKeyResponse.model_validate(key)


@public_router.get("/site")
async def public_site(
    access: Annotated[WebsiteAccess, Depends(require_website_key)],
) -> None:
    raise APIError(501, "not_implemented", "Public site content is not implemented.")
