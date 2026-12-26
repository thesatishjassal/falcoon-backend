from app.integrations.payments import FakePaymentAdapter


class FakePayPalAdapter(FakePaymentAdapter):
    def __init__(self) -> None:
        super().__init__("paypal")
