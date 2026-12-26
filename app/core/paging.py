import base64
import binascii
import json
from typing import TypeVar

from pydantic import BaseModel, Field

from app.core.errors import APIError

T = TypeVar("T")


class PageResponse[T](BaseModel):
    items: list[T]
    next_cursor: str | None = None


def encode_cursor(values: tuple[str, str]) -> str:
    raw = json.dumps(values, separators=(",", ":")).encode()
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def decode_cursor(cursor: str) -> tuple[str, str]:
    try:
        raw = base64.urlsafe_b64decode(cursor + "=" * (-len(cursor) % 4))
        values = json.loads(raw)
    except (ValueError, binascii.Error, json.JSONDecodeError) as exc:
        raise APIError(
            422,
            "validation_failed",
            "The cursor is invalid.",
            {"cursor": "invalid"},
        ) from exc
    if (
        not isinstance(values, list)
        or len(values) != 2
        or not all(isinstance(value, str) for value in values)
    ):
        raise APIError(422, "validation_failed", "The cursor is invalid.", {"cursor": "invalid"})
    return values[0], values[1]


class PageParams(BaseModel):
    limit: int = Field(default=20, ge=1, le=100)
    cursor: str | None = None
