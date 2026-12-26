from app.integrations.meetings import FakeMeetingAdapter


class FakeGoogleMeetAdapter(FakeMeetingAdapter):
    def __init__(self) -> None:
        super().__init__("google_meet")
