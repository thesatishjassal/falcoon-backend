from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.auth import AuthenticatedUser, get_current_coach
from app.core.errors import APIError

router = APIRouter(
    tags=["notifications"],
    responses={501: {"description": "Endpoint not implemented yet."}},
)


@router.get("/coach/notifications")
async def list_notifications(
    user: Annotated[AuthenticatedUser, Depends(get_current_coach)],
) -> None:
    raise APIError(501, "not_implemented", "Notifications are not implemented yet.")


@router.get("/coach/events")
async def stream_events(
    user: Annotated[AuthenticatedUser, Depends(get_current_coach)],
) -> None:
    raise APIError(501, "not_implemented", "Live events are not implemented yet.")
