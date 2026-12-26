from datetime import UTC, datetime
from typing import Annotated

from pydantic import AfterValidator


def require_utc(value: datetime) -> datetime:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("Datetime must include a timezone.")
    return value.astimezone(UTC)


UtcDateTime = Annotated[datetime, AfterValidator(require_utc)]
