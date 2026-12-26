
from fastapi import APIRouter, Request

from app.core.errors import APIError

router = APIRouter(
    prefix="/webhooks",
    tags=["payments"],
    responses={501: {"description": "Endpoint not implemented yet."}},
)


@router.post("/{provider}")
async def receive_webhook(provider: str, request: Request) -> None:
    raise APIError(501, "not_implemented", "Provider webhooks are not implemented yet.")
