from app.integrations.meetings import FakeMeetingAdapter


class FakeZoomAdapter(FakeMeetingAdapter):
    def __init__(self) -> None:
        super().__init__("zoom")
