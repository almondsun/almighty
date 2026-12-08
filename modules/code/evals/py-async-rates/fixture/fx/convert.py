from decimal import Decimal

from fx.rates import fetch_rate


def convert(amount: Decimal, source: str, target: str) -> Decimal:
    return (amount * fetch_rate(source, target)).quantize(Decimal("0.01"))
