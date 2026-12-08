from decimal import Decimal

from fx.rates import fetch_rate


def quote(amount: Decimal, source: str, target: str) -> str:
    rate = fetch_rate(source, target)
    return f"{amount} {source} = {(amount * rate).quantize(Decimal('0.01'))} {target} (rate {rate})"
