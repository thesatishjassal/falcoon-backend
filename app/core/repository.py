from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import APIError


async def get_owned_record[ModelT](
    session: AsyncSession,
    model: type[ModelT],
    record_id: str,
    coach_id: str,
) -> ModelT:
    result = await session.execute(
        select(model).where(model.id == record_id, model.coach_id == coach_id)  # type: ignore[attr-defined]
    )
    record = result.scalar_one_or_none()
    if record is None:
        raise APIError(404, "not_found", "The requested resource was not found.")
    return record
