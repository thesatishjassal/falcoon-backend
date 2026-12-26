from typing import Annotated

from fastapi import APIRouter, Depends, Request

from app.core.auth import AuthenticatedUser, get_current_coach
from app.core.errors import APIError
from app.core.security import require_same_origin
from app.modules.catalogue.schemas import (
    AvailabilityUpdate,
    PageCreate,
    PageUpdate,
    SessionCreate,
    SessionUpdate,
)

router = APIRouter(
    prefix="/coach",
    tags=["catalogue"],
    responses={501: {"description": "Endpoint not implemented yet."}},
)


def _not_implemented() -> None:
    raise APIError(501, "not_implemented", "This endpoint is not implemented yet.")


@router.get("/today")
async def today(
    user: Annotated[AuthenticatedUser, Depends(get_current_coach)],
) -> None:
    _not_implemented()


@router.get("/sessions")
async def list_sessions(
    user: Annotated[AuthenticatedUser, Depends(get_current_coach)],
) -> None:
    _not_implemented()


@router.post("/sessions", dependencies=[Depends(require_same_origin)])
async def create_session(
    request: SessionCreate,
    user: Annotated[AuthenticatedUser, Depends(get_current_coach)],
) -> None:
    _not_implemented()


@router.patch("/sessions/{session_id}", dependencies=[Depends(require_same_origin)])
async def update_session(
    session_id: str,
    request: SessionUpdate,
    user: Annotated[AuthenticatedUser, Depends(get_current_coach)],
) -> None:
    _not_implemented()


@router.delete("/sessions/{session_id}", dependencies=[Depends(require_same_origin)])
async def deactivate_session(
    session_id: str,
    user: Annotated[AuthenticatedUser, Depends(get_current_coach)],
) -> None:
    _not_implemented()


@router.get("/availability")
async def get_availability(
    user: Annotated[AuthenticatedUser, Depends(get_current_coach)],
) -> None:
    _not_implemented()


@router.put("/availability", dependencies=[Depends(require_same_origin)])
async def replace_availability(
    request: AvailabilityUpdate,
    user: Annotated[AuthenticatedUser, Depends(get_current_coach)],
) -> None:
    _not_implemented()


@router.post("/connections/{provider}/start", dependencies=[Depends(require_same_origin)])
async def start_connection(
    provider: str,
    user: Annotated[AuthenticatedUser, Depends(get_current_coach)],
) -> None:
    _not_implemented()


@router.get("/pages/{page_id}")
async def get_page(
    page_id: str,
    user: Annotated[AuthenticatedUser, Depends(get_current_coach)],
) -> None:
    _not_implemented()


@router.patch("/pages/{page_id}", dependencies=[Depends(require_same_origin)])
async def update_page(
    page_id: str,
    request: PageUpdate,
    user: Annotated[AuthenticatedUser, Depends(get_current_coach)],
) -> None:
    _not_implemented()


@router.post("/pages", dependencies=[Depends(require_same_origin)])
async def create_page(
    request: PageCreate,
    user: Annotated[AuthenticatedUser, Depends(get_current_coach)],
) -> None:
    _not_implemented()


@router.post("/uploads", dependencies=[Depends(require_same_origin)])
async def create_upload(
    request: Request,
    user: Annotated[AuthenticatedUser, Depends(get_current_coach)],
) -> None:
    _not_implemented()
