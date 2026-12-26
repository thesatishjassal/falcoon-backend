from app.integrations.payments import FakePaymentAdapter


class FakeStripeAdapter(FakePaymentAdapter):
    def __init__(self) -> None:
        super().__init__("stripe")
