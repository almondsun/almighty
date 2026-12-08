from decimal import Decimal

_RATES = {("EUR", "USD"): Decimal("1.08"), ("USD", "EUR"): Decimal("0.93"), ("EUR", "COP"): Decimal("4400")}


def fetch_rate(source: str, target: str) -> Decimal:
    """Today this reads a table; it will call a remote service."""
    if source == target:
        return Decimal("1")
    return _RATES[(source, target)]
