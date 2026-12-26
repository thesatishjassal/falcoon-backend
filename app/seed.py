import asyncio
import secrets
from datetime import UTC, datetime, time, timedelta

from sqlalchemy import select

from app.core.database import async_session_factory
from app.core.ids import new_id
from app.core.security import hash_password
from app.core.tenant import set_admin_context
from app.modules.bookings.models import Booking
from app.modules.catalogue.models import AvailabilityRule, Session
from app.modules.clients.models import Client
from app.modules.identity.models import Coach, Entitlement, User


async def seed() -> None:
    async with async_session_factory() as session:
        async with session.begin():
            await set_admin_context(session)
            for index in (1, 2):
                slug = f"sample-coach-{index}"
                result = await session.execute(select(Coach).where(Coach.slug == slug))
                coach = result.scalar_one_or_none()
                if coach is not None:
                    continue
                user = User(
                    id=new_id("usr"),
                    email=f"coach{index}@example.invalid",
                    password_hash=hash_password(secrets.token_urlsafe(32)),
                    role="coach",
                    email_verified_at=datetime.now(UTC),
                )
                coach = Coach(
                    id=new_id("co"),
                    user_id=user.id,
                    slug=slug,
                    name=f"Sample Coach {index}",
                )
                offering = Session(
                    id=new_id("ses"),
                    coach_id=coach.id,
                    title="Introductory consultation",
                    minutes=45,
                    price_pence=4500,
                    currency="GBP",
                )
                client = Client(
                    id=new_id("cli"),
                    coach_id=coach.id,
                    name=f"Sample Client {index}",
                    email=f"client{index}@example.invalid",
                )
                starts_at = datetime.now(UTC).replace(
                    hour=10, minute=0, second=0, microsecond=0
                ) + timedelta(days=7 + index)
                session.add_all(
                    [
                        user,
                        coach,
                        Entitlement(
                            id=new_id("ent"),
                            coach_id=coach.id,
                            product="consultations",
                        ),
                        offering,
                        client,
                        Booking(
                            id=new_id("bok"),
                            coach_id=coach.id,
                            client_id=client.id,
                            session_id=offering.id,
                            starts_at=starts_at,
                            ends_at=starts_at + timedelta(minutes=45),
                            status="confirmed",
                            price_pence=4500,
                            currency="GBP",
                        ),
                    ]
                )
                session.add_all(
                    AvailabilityRule(
                        id=new_id("av"),
                        coach_id=coach.id,
                        weekday=weekday,
                        start_time=time(9),
                        end_time=time(17),
                    )
                    for weekday in range(5)
                )


def main() -> None:
    asyncio.run(seed())


if __name__ == "__main__":
    main()
