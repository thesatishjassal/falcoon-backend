from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Header, Query

from app.core.auth import AuthenticatedUser, get_current_client, get_current_coach
from app.core.errors import APIError
from app.core.security import require_same_origin
from app.modules.bookings.schemas import BookingCreate
from app.modules.identity.dependencies import WebsiteAccess, require_website_key

router = APIRouter(
    tags=["bookings"],
    responses={501: {"description": "Endpoint not implemented yet."}},
)


def _not_implemented() -> None:
    raise APIError(501, "not_implemented", "This endpoint is not implemented yet.")


@router.get("/public/sessions/{session_id}/slots")
async def list_slots(
    session_id: str,
    access: Annotated[WebsiteAccess, Depends(require_website_key)],
    from_at: Annotated[datetime, Query(alias="from")],
    to_at: Annotated[datetime, Query(alias="to")],
) -> None:
    _not_implemented()


@router.post(
    "/public/bookings",
    status_code=201,
)
async def create_public_booking(
    request: BookingCreate,
    access: Annotated[WebsiteAccess, Depends(require_website_key)],
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=1, max_length=128)],
) -> None:
    _not_implemented()


@router.get("/public/bookings/{booking_id}")
async def get_public_booking_status(
    booking_id: str,
    access: Annotated[WebsiteAccess, Depends(require_website_key)],
    booking_token: Annotated[str, Query(min_length=20, max_length=4096)],
) -> None:
    _not_implemented()


@router.post(
    "/coach/bookings/{booking_id}/cancel",
    dependencies=[Depends(require_same_origin)],
)
async def cancel_booking(
    booking_id: str,
    user: Annotated[AuthenticatedUser, Depends(get_current_coach)],
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=1, max_length=128)],
) -> None:
    _not_implemented()


@router.get("/coach/bookings")
async def list_coach_bookings(
    user: Annotated[AuthenticatedUser, Depends(get_current_coach)],
) -> None:
    _not_implemented()


@router.get("/client/bookings")
async def list_client_bookings(
    user: Annotated[AuthenticatedUser, Depends(get_current_client)],
) -> None:
    _not_implemented()
