from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CoachResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    slug: str
    brand_colour: str
    timezone: str
    status: str


class EntitlementUpdate(BaseModel):
    product: str = Field(min_length=1, max_length=60)
    active_until: datetime | None = None


class WebsiteKeyCreate(BaseModel):
    allowed_domains: list[str] = Field(min_length=1, max_length=20)
