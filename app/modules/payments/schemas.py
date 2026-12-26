from pydantic import BaseModel, Field


class PaymentResponse(BaseModel):
    id: str
    provider: str
    amount_pence: int = Field(ge=0)
    status: str


class WebhookResult(BaseModel):
    received: bool
    duplicate: bool
