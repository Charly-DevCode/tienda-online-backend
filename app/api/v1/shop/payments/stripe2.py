from decimal import ROUND_HALF_UP, Decimal

import stripe

from app.core.config import settings
from app.enums.payment import TypeCurrency

stripe.api_key = settings.STRIPE_SECRET_KEY


def stripe_create_payment(
    amount: Decimal,
    currency: str = TypeCurrency.USD.value,
) -> stripe.PaymentIntent:
    currency_code: str = currency.lower()
    multiplier: Decimal = Decimal("1") if currency_code == "ars" else Decimal("100")
    stripe_amount: int = int(
        (amount * multiplier).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    )

    try:
        payment_intent = stripe.PaymentIntent.create(
            amount=stripe_amount,
            currency=currency_code,
            payment_method_types=["card"],
        )
        return payment_intent
    except stripe.StripeError:
        raise