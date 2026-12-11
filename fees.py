from decimal import Decimal, ROUND_HALF_UP

FEE_RATE = Decimal("0.03")
MINIMUM_FEE = Decimal("2.00")
CENT = Decimal("0.01")


def calculate_fee(amount: Decimal) -> Decimal:
    """3% of the amount, rounded to the cent, never below USD 2.00."""
    fee = (amount * FEE_RATE).quantize(CENT, rounding=ROUND_HALF_UP)
    return max(fee, MINIMUM_FEE)
