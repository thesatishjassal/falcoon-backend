from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class PaymentIntent:
    provider: str
    client_secret: str
    account_id: str


class PaymentAdapter(Protocol):
    async def create_payment(
        self,
        amount_pence: int,
        currency: str,
        account_id: str,
        idempotency_key: str,
    ) -> PaymentIntent: ...

    async def refund(
        self,
        provider_ref: str,
        amount_pence: int,
        idempotency_key: str,
    ) -> str: ...

    def verify_webhook(self, body: bytes, headers: dict[str, str]) -> bool: ...


class FakePaymentAdapter:
    def __init__(self, provider: str) -> None:
        self.provider = provider
        self.payments: dict[str, PaymentIntent] = {}
        self.refunds: dict[str, str] = {}

    async def create_payment(
        self,
        amount_pence: int,
        currency: str,
        account_id: str,
        idempotency_key: str,
    ) -> PaymentIntent:
        if amount_pence < 0 or not currency:
            raise ValueError("A nonnegative amount and currency are required.")
        if idempotency_key not in self.payments:
            self.payments[idempotency_key] = PaymentIntent(
                provider=self.provider,
                client_secret=f"fake_{self.provider}_{idempotency_key}",
                account_id=account_id,
            )
        return self.payments[idempotency_key]

    async def refund(
        self,
        provider_ref: str,
        amount_pence: int,
        idempotency_key: str,
    ) -> str:
        if amount_pence < 0:
            raise ValueError("Refund amount must be nonnegative.")
        if idempotency_key not in self.refunds:
            self.refunds[idempotency_key] = f"fake_refund_{provider_ref}"
        return self.refunds[idempotency_key]

    def verify_webhook(self, body: bytes, headers: dict[str, str]) -> bool:
        return bool(body) and headers.get("x-fake-signature") == "valid"
