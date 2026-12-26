import pytest

from app.integrations.paypal import FakePayPalAdapter
from app.integrations.stripe import FakeStripeAdapter
from app.integrations.zoom import FakeZoomAdapter


@pytest.mark.asyncio
async def test_fake_payment_adapters_are_idempotent() -> None:
    for adapter in (FakeStripeAdapter(), FakePayPalAdapter()):
        first = await adapter.create_payment(4500, "GBP", "acct_fake", "request-1")
        repeated = await adapter.create_payment(4500, "GBP", "acct_fake", "request-1")

        assert repeated == first
        assert first.provider in {"stripe", "paypal"}


@pytest.mark.asyncio
async def test_fake_meeting_adapter_returns_placeholder_url() -> None:
    meeting = await FakeZoomAdapter().create_meeting("booking-1", "2026-12-27T10:00:00Z")

    assert meeting.provider == "zoom"
    assert meeting.meeting_url.endswith("/booking-1")
