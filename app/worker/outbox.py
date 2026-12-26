import logging
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.integrations.email import OutboundEmail, email_sender
from app.modules.notifications.models import Outbox

logger = logging.getLogger(__name__)
MAX_ATTEMPTS = 10
LEASE = timedelta(minutes=5)


async def dispatch(event_type: str, payload: dict[str, Any]) -> None:
    if event_type == "email.send":
        required = ("to", "subject", "body")
        if not all(isinstance(payload.get(key), str) for key in required):
            raise ValueError("email.send payload is invalid")
        await email_sender.send(
            OutboundEmail(
                to=payload["to"],
                subject=payload["subject"],
                body=payload["body"],
            )
        )
        return
    raise ValueError(f"No outbox handler registered for event type {event_type!r}")


async def process_outbox_batch(
    sessions: async_sessionmaker[AsyncSession],
    *,
    limit: int = 20,
) -> int:
    async with sessions() as session:
        async with session.begin():
            result = await session.execute(
                select(Outbox)
                .where(
                    Outbox.sent_at.is_(None),
                    Outbox.available_at <= datetime.now(UTC),
                    Outbox.attempts < MAX_ATTEMPTS,
                )
                .order_by(Outbox.created_at, Outbox.id)
                .limit(limit)
                .with_for_update(skip_locked=True)
            )
            claimed = list(result.scalars())
            claimed_data = [
                (record.id, record.event_type, record.payload, record.attempts + 1)
                for record in claimed
            ]
            for record in claimed:
                record.attempts += 1
                record.available_at = datetime.now(UTC) + LEASE

    for event_id, event_type, payload, attempts in claimed_data:
        try:
            await dispatch(event_type, payload)
        except Exception as exc:
            delay_seconds = min(60 * 2 ** (attempts - 1), 3600)
            async with sessions() as session:
                async with session.begin():
                    record = await session.get(Outbox, event_id)
                    if record is not None and record.sent_at is None:
                        record.available_at = datetime.now(UTC) + timedelta(
                            seconds=delay_seconds
                        )
                        record.last_error = type(exc).__name__
            logger.warning(
                "Outbox event will retry",
                extra={
                    "outbox_id": event_id,
                    "event_type": event_type,
                    "attempt": attempts,
                    "error_type": type(exc).__name__,
                },
            )
        else:
            async with sessions() as session:
                async with session.begin():
                    record = await session.get(Outbox, event_id)
                    if record is not None and record.sent_at is None:
                        record.sent_at = datetime.now(UTC)
                        record.last_error = None
    return len(claimed_data)
