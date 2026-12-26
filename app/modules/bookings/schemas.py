from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class PublicClientInput(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    email: EmailStr
    timezone: str = Field(min_length=1, max_length=80)


class BookingCreate(BaseModel):
    session_id: str
    starts_at: datetime
    client: PublicClientInput
    payment_provider: Literal["stripe", "paypal"]


class BookingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    session_id: str
    starts_at: datetime
    ends_at: datetime
    status: str
    price_pence: int
    currency: str
    hold_expires_at: datetime | None
