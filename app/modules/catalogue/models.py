from datetime import date as DateValue
from datetime import datetime, time

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Time,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.ids import new_id
from app.db.base import Base

json_type = JSON().with_variant(JSONB, "postgresql")


class Page(Base):
    __tablename__ = "pages"
    __table_args__ = (
        CheckConstraint("version > 0", name="page_positive_version"),
        UniqueConstraint("coach_id", "page_type", "version"),
    )

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default=lambda: new_id("page"))
    coach_id: Mapped[str] = mapped_column(
        ForeignKey("coaches.id", ondelete="CASCADE"), nullable=False, index=True
    )
    page_type: Mapped[str] = mapped_column(String(60), nullable=False)
    content: Mapped[dict[str, object]] = mapped_column(json_type, nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class Session(Base):
    __tablename__ = "sessions"
    __table_args__ = (
        CheckConstraint("minutes > 0", name="session_positive_duration"),
        CheckConstraint("price_pence >= 0", name="session_nonnegative_price"),
        UniqueConstraint("coach_id", "id", name="uq_sessions_coach_id"),
        Index("ix_sessions_coach_active", "coach_id", "active"),
    )

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default=lambda: new_id("ses"))
    coach_id: Mapped[str] = mapped_column(
        ForeignKey("coaches.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    price_pence: Mapped[int] = mapped_column(Integer, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="GBP")
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )


class AvailabilityRule(Base):
    __tablename__ = "availability_rules"
    __table_args__ = (
        CheckConstraint("weekday BETWEEN 0 AND 6", name="availability_valid_weekday"),
        CheckConstraint("start_time < end_time", name="availability_rule_time_order"),
        UniqueConstraint("coach_id", "weekday", "start_time", "end_time"),
    )

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default=lambda: new_id("av"))
    coach_id: Mapped[str] = mapped_column(
        ForeignKey("coaches.id", ondelete="CASCADE"), nullable=False, index=True
    )
    weekday: Mapped[int] = mapped_column(Integer, nullable=False)
    start_time: Mapped[time] = mapped_column(Time, nullable=False)
    end_time: Mapped[time] = mapped_column(Time, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class AvailabilityException(Base):
    __tablename__ = "availability_exceptions"
    __table_args__ = (
        CheckConstraint(
            "(start_time IS NULL AND end_time IS NULL) OR "
            "(start_time IS NOT NULL AND end_time IS NOT NULL AND start_time < end_time)",
            name="availability_exception_time_order",
        ),
        UniqueConstraint("coach_id", "date", "start_time", "end_time"),
        Index("ix_availability_exceptions_coach_date", "coach_id", "date"),
    )

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default=lambda: new_id("avx"))
    coach_id: Mapped[str] = mapped_column(
        ForeignKey("coaches.id", ondelete="CASCADE"), nullable=False
    )
    date: Mapped[DateValue] = mapped_column(Date, nullable=False)
    start_time: Mapped[time | None] = mapped_column(Time)
    end_time: Mapped[time | None] = mapped_column(Time)
    is_blocked: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
