from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Meeting:
    provider: str
    meeting_url: str
    provider_id: str


class MeetingAdapter(Protocol):
    async def create_meeting(self, booking_id: str, starts_at: str) -> Meeting: ...

    async def cancel_meeting(self, provider_id: str) -> None: ...


class FakeMeetingAdapter:
    def __init__(self, provider: str) -> None:
        self.provider = provider

    async def create_meeting(self, booking_id: str, starts_at: str) -> Meeting:
        return Meeting(
            provider=self.provider,
            meeting_url=f"https://meet.example.invalid/{booking_id}",
            provider_id=f"fake_{self.provider}_{booking_id}",
        )

    async def cancel_meeting(self, provider_id: str) -> None:
        return None
