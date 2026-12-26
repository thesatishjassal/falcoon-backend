from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.auth import AuthenticatedUser, get_current_admin
from app.core.errors import APIError
from app.core.security import require_same_origin
from app.modules.admin.schemas import EntitlementUpdate, WebsiteKeyCreate

router = APIRouter(
    prefix="/admin",
    tags=["admin"],
    responses={501: {"description": "Endpoint not implemented yet."}},
)


def _not_implemented() -> None:
    raise APIError(501, "not_implemented", "This endpoint is not implemented yet.")


@router.get("/coaches")
async def list_coaches(
    user: Annotated[AuthenticatedUser, Depends(get_current_admin)],
) -> None:
    _not_implemented()


@router.put(
    "/coaches/{coach_id}/entitlements",
    dependencies=[Depends(require_same_origin)],
)
async def update_entitlement(
    coach_id: str,
    request: EntitlementUpdate,
    user: Annotated[AuthenticatedUser, Depends(get_current_admin)],
) -> None:
    _not_implemented()


@router.get("/website-keys")
async def list_website_keys(
    user: Annotated[AuthenticatedUser, Depends(get_current_admin)],
) -> None:
    _not_implemented()


@router.post("/website-keys", dependencies=[Depends(require_same_origin)])
async def create_website_key(
    request: WebsiteKeyCreate,
    user: Annotated[AuthenticatedUser, Depends(get_current_admin)],
) -> None:
    _not_implemented()
