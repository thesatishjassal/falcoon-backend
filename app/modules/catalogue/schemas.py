from datetime import date, datetime, time

from pydantic import BaseModel, ConfigDict, Field


class SessionCreate(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    minutes: int = Field(ge=5, le=480)
    price_pence: int = Field(ge=0)
    currency: str = Field(default="GBP", pattern=r"^[A-Z]{3}$")
    active: bool = True


class SessionUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=160)
    minutes: int | None = Field(default=None, ge=5, le=480)
    price_pence: int | None = Field(default=None, ge=0)
    active: bool | None = None


class SessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    minutes: int
    price_pence: int
    currency: str
    active: bool


class PageCreate(BaseModel):
    page_type: str = Field(min_length=1, max_length=60)
    content: dict[str, object]


class PageUpdate(BaseModel):
    content: dict[str, object] | None = None
    published: bool | None = None


class PageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    page_type: str
    content: dict[str, object]
    version: int
    published_at: datetime | None


class AvailabilityRuleInput(BaseModel):
    weekday: int = Field(ge=0, le=6)
    start_time: time
    end_time: time


class AvailabilityExceptionInput(BaseModel):
    date: date
    start_time: time | None = None
    end_time: time | None = None
    is_blocked: bool = True


class AvailabilityUpdate(BaseModel):
    weekly_hours: list[AvailabilityRuleInput]
    exceptions: list[AvailabilityExceptionInput]


class PublicSiteResponse(BaseModel):
    coach: dict[str, object]
    pages: list[PageResponse]
    sessions: list[SessionResponse]
