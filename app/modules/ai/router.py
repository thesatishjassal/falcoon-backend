from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.auth import AuthenticatedUser, get_current_coach
from app.core.errors import APIError
from app.modules.ai.schemas import AIDraftRequest

router = APIRouter(
    prefix="/coach/ai",
    tags=["ai"],
    responses={501: {"description": "Endpoint not implemented yet."}},
)


@router.post("/draft")
async def draft_page(
    request: AIDraftRequest,
    user: Annotated[AuthenticatedUser, Depends(get_current_coach)],
) -> None:
    raise APIError(501, "not_implemented", "AI features are not implemented yet.")
