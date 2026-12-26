from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.auth import AuthenticatedUser, get_current_coach
from app.core.errors import APIError

router = APIRouter(
    prefix="/coach/clients",
    tags=["clients"],
    responses={501: {"description": "Endpoint not implemented yet."}},
)


@router.get("")
async def list_clients(
    user: Annotated[AuthenticatedUser, Depends(get_current_coach)],
) -> None:
    raise APIError(501, "not_implemented", "Client management is not implemented yet.")
